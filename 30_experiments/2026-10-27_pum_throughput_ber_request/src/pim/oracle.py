"""Independent streaming-exposure oracle for the PIM functional engine.

This module never imports the production model, locator, source constructor,
wrap helper or generic decoder. It reconstructs checks from frozen original W,
walks global bit opportunities in sequence and uses arithmetic toggles/modulo.
"""


def signed(value,bits):
    return (value+2**(bits-1))%(2**bits)-2**(bits-1)


def toggle(raw,bit):
    power=2**bit
    return raw-power if (raw//power)%2 else raw+power


def clamp_bit(value,width,bit,one):
    raw=value%(2**width)
    if bit<width:
        current=(raw//(2**bit))%2
        if current!=one:
            raw += 2**bit if one else -(2**bit)
    return signed(raw,width)


def decoder(values,g,widths):
    data=list(values[:g])
    errors=[sum((i+1)**a*x for i,x in enumerate(data))-values[g+a] for a in range(3)]
    if not any(errors):
        return "PASS",list(values),errors
    nonzero=[i for i,v in enumerate(errors) if v]
    index=None
    delta=None
    if len(nonzero)==1:
        index=g+nonzero[0]
        delta=-errors[nonzero[0]]
    elif errors[0]!=0:
        q,r=divmod(errors[1],errors[0])
        if r==0 and 1<=q<=g and errors[2]==q*q*errors[0]:
            index=q-1
            delta=errors[0]
    if index is None:
        return "DUE",list(values),errors
    candidate=list(values)
    candidate[index]-=delta
    if not -2**(widths[index]-1)<=candidate[index]<=2**(widths[index]-1)-1:
        return "DUE",list(values),errors
    if any(sum((i+1)**a*x for i,x in enumerate(candidate[:g]))!=candidate[g+a] for a in range(3)):
        return "DUE",list(values),errors
    return "CORRECTED",candidate,errors


def execute(prepared,panel,sites,lane,mode,bit):
    k=prepared['K']
    positions=sorted(sites)
    assert len(set(positions))==len(positions)
    next_position=0
    exposure=0
    captures=[]
    actual_gold=[]
    actual_widths=[]
    source_changes=0
    manifested_updates=0
    overflows=0
    touched_dots=0
    resets=0
    injected_groups=set()
    ordinal=0
    for group_index,start in enumerate(range(0,prepared['M'],61)):
        data=prepared['W'][start:start+61]
        g=len(data)
        sources=[list(row) for row in data]
        for power in range(3):
            sources.append([sum(row[j]*(i+1)**power for i,row in enumerate(data)) for j in range(k)])
        gold=[sum(row[j]*prepared['x'][j] for j in range(k)) for row in sources]
        returned=[]
        widths=[]
        for coordinate,row in enumerate(sources):
            role=coordinate if coordinate<g else 61+coordinate-g
            mapping=prepared['mapping']
            if mapping in ('identity','normal'):
                owner=role
            elif mapping in ('permuted','rotating'):
                owner=(role*17+group_index*7)%64
            elif mapping in ('time_reused','reused32'):
                owner=role%32
            elif mapping in ('shared_checker','shared_owner'):
                owner=role if coordinate<g else 63
            elif mapping=='shared_data_checker':
                owner=role if coordinate<g else 0
            else:
                raise AssertionError(mapping)
            assert prepared['dots'][ordinal]['owner']==owner
            which=0 if coordinate<g else coordinate-g+1
            source_width=(8,14,19,25)[which]
            product_width=source_width+8
            width=prepared['contract']['accumulator_bits'][which]
            widths.append(width)
            active=panel=='persistent_lane' and owner==lane
            touched=active
            if active:
                injected_groups.add(group_index)
            value=0
            resets+=1
            if active and mode.startswith('accumulator_'):
                value=clamp_bit(value,width,bit,int(mode.endswith('1')))
            for j,original_coefficient in enumerate(row):
                coefficient=original_coefficient
                if panel=='storage_iid':
                    end=exposure+source_width
                    raw=coefficient%2**source_width
                    mutated=False
                    while next_position<len(positions) and positions[next_position]<end:
                        location=positions[next_position]
                        assert location>=exposure
                        raw=toggle(raw,location-exposure)
                        next_position+=1
                        mutated=True
                    if mutated:
                        touched=True
                        injected_groups.add(group_index)
                        source_changes+=1
                    coefficient=signed(raw,source_width)
                    exposure=end
                product=coefficient*prepared['x'][j]
                if active and mode in ('product_stuck0','product0'):
                    product=0
                if active and mode in ('product_sign_inversion','product_sign'):
                    product=-product
                product=signed(product,product_width)
                mathematical=value+product
                overflows+=int(not -2**(width-1)<=mathematical<=2**(width-1)-1)
                before=signed(mathematical,width)
                value=before
                if panel=='accumulator_iid':
                    end=exposure+width
                    raw=value%2**width
                    while next_position<len(positions) and positions[next_position]<end:
                        location=positions[next_position]
                        assert location>=exposure
                        raw=toggle(raw,location-exposure)
                        next_position+=1
                        touched=True
                        injected_groups.add(group_index)
                    value=signed(raw,width)
                    exposure=end
                if active and mode.startswith('accumulator_'):
                    value=clamp_bit(value,width,bit,int(mode.endswith('1')))
                manifested_updates+=int(value!=before)
            touched_dots+=int(touched)
            returned.append(value)
            ordinal+=1
        captures.append(returned)
        actual_gold.append(gold)
        actual_widths.append(widths)
    assert next_position==len(positions)
    if panel!='persistent_lane':
        assert exposure==prepared['N_accumulator' if panel=='accumulator_iid' else 'N_storage']
    records=[]
    for group_index,(received,gold,widths) in enumerate(zip(captures,actual_gold,actual_widths)):
        g=len(received)-3
        status,published,s=decoder(received,g,widths)
        qd=sum(x!=y for x,y in zip(received[:g],gold[:g]))
        qc=sum(x!=y for x,y in zip(received[g:],gold[g:]))
        exact_data=status!='DUE' and published[:g]==gold[:g]
        exact_word=status!='DUE' and published==gold
        records.append(dict(group=group_index,g=g,received=received,published=published if status!='DUE' else [],
            syndrome=s,status=status,Q_data=qd,Q_check=qc,exact_data=exact_data,exact_codeword=exact_word,
            corrected_data_accepted=bool(qd) and exact_data,checksum_only_wrong=qd==0 and qc>0))
    due=any(g['status']=='DUE' for g in records)
    exact=not due and all(g['exact_data'] for g in records)
    wrong=not due and not exact
    injected=bool(sites) or panel=='persistent_lane'
    return dict(groups=records,exact_accepted=int(exact),due=int(due),wrong_accepted=int(wrong),
        miscorrected_accepted=int(wrong and any(g['status']=='CORRECTED' for g in records)),
        alarm=int(any(any(g['syndrome']) for g in records)),
        prewrong_data=sum(g['Q_data']>0 for g in records),
        corrected_data_accepted=sum(g['corrected_data_accepted'] for g in records),
        prewrong_codeword=sum(g['Q_data']+g['Q_check']>0 for g in records),
        restored_codeword_accepted=sum(g['exact_codeword'] and g['Q_data']+g['Q_check']>0 for g in records),
        checksum_only_wrong=sum(g['checksum_only_wrong'] for g in records),
        checksum_only_restored=sum(g['checksum_only_wrong'] and g['exact_codeword'] for g in records),
        injected_any=int(injected),masked_codeword=int(injected and all(g['Q_data']+g['Q_check']==0 for g in records)),
        injected_checkpoints=len(injected_groups),
        masked_checkpoints=sum(g['group'] in injected_groups and g['Q_data']+g['Q_check']==0 for g in records),
        source_changed_words=source_changes,manifested_updates=manifested_updates,
        overflow_updates=overflows,touched_dots=touched_dots,resets=resets,updates=ordinal*k)
