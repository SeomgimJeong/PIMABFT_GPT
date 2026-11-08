#!/usr/bin/env python3
"""Pinned native gem5 build and controls. No automatic timeout or host-DUT fallback.

The simulator cache is external. Repository artifacts contain source/patch/hash
receipts and outputs, never another copy of the simulator or its object tree.
"""
import argparse, fcntl, hashlib, json, os, shlex, shutil, subprocess, sys, time, struct
from pathlib import Path

HERE=Path(__file__).resolve().parent
CAMPAIGN=HERE.parent
REPO=CAMPAIGN.parents[1]
PIN="f430790813eaefdd092335f1a03c632cb6c53a85"
URL="https://github.com/tud-ccc/gem5-CIMD"
PATCH=HERE/"patches/0001-piec-mat16-research.patch"


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def save(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');temporary.replace(path)


def stats_sections(path):
    """Preserve exact integer counters, including values beyond float53bits."""
    sections=[];current=None
    for line in Path(path).read_text().splitlines():
        if 'Begin Simulation Statistics' in line:current={}
        elif 'End Simulation Statistics' in line:
            if current is not None:sections.append(current);current=None
        elif current is not None:
            parts=line.split('#',1)[0].split()
            if len(parts)==2:
                try:current[parts[0]]=int(parts[1])
                except ValueError:
                    try:current[parts[0]]=float(parts[1])
                    except ValueError:pass
    return sections


class UnsupportedNative(RuntimeError):
    """Required research feature has not been implemented or qualified."""
    pass


class Driver:
    def __init__(self,args):
        self.a=args;self.out=args.output.resolve();self.out.mkdir(parents=True,exist_ok=True)
        self.cache=args.cache.resolve();self.sim=self.cache.with_name(self.cache.name+'-upstream')
        self.metadata=self.cache/'.piec';self.metadata.mkdir(parents=True,exist_ok=True)
        self.env=dict(os.environ)
        tools=REPO/'30_experiments/2026-10-27_pum_throughput_ber_request/third_party/build_tools'
        self.env['PYTHONPATH']=str(tools)+os.pathsep+self.env.get('PYTHONPATH','')
        self.records=[];self.gemv_cases=[];self.actual_full_GEMV_completed=False
        self.features={
            'signed_full_product_8x8_10x8_11x8':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'wide_signed_add_and_bounded_equal_width_add':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'physical_rows_1024_and_8MiB_contiguous_allocator':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'selected_chip_MAT_column_functional_masks':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'AP_AAP_physical_scratch_and_special_row_binding':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'ROWOP_response_after_microprogram_completion':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'checked_event_lifecycle_over255_and_full256_offer_wave':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'LC_GB_functional_bitplanes':'IMPLEMENTED_NOT_NATIVE_QUALIFIED',
            'LC_GB_timing':'MODEL_SERIAL_DDR_TRANSACTIONS_NOT_CALIBRATED_LC_CIRCUIT',
            'ideal_chip_MAT_column_mask_timing':'MODEL_IDEAL_SELECTION_NO_EXTRA_CONTROL_LATENCY',
            'row_lifetime_full_GEMV':'OPEN',
            'controller_correction_capture_feedback_ring16':'IMPLEMENTED_MODEL_NOT_NATIVE_QUALIFIED',
            'silicon_or_LPDDR6_calibration':'OPEN'}
        validated=self.metadata/'native_validation.json'
        if validated.exists():
            prior=json.loads(validated.read_text())
            if PATCH.exists() and prior.get('patch_sha256')==digest(PATCH) and prior.get('qualification_inputs')==self.qualification_inputs():
                self.features.update(prior.get('features',{}))

    def qualification_inputs(self):
        """A patch alone cannot qualify changed guest controls or their driver."""
        files=[HERE/'native_driver.py',HERE/'configs/piec_gemv.py',HERE/'geometry_validation.py',
            HERE/'piec_movement.hh',HERE/'piec_checkpoint.hh',
            HERE/'native/piec_rowop.hh',HERE/'native/piec_primitive.hh',HERE/'native/piec_event_counter.hh',
            CAMPAIGN/'validation/native_extension_test.cpp',CAMPAIGN/'validation/piec_event_regression.cpp']
        files += [CAMPAIGN/'workloads'/name for name in ('upstream_control.cpp','piec_allocator_validation.cpp',
            'piec_arithmetic.cpp','piec_movement.cpp','piec_checkpoint.cpp','piec_op.hh')]
        return {str(path.relative_to(CAMPAIGN)):digest(path) for path in files}

    def gemv_inputs(self):
        return {str(path.relative_to(CAMPAIGN)):digest(path) for path in
            [CAMPAIGN/'workloads/piec_gemv.cpp',CAMPAIGN/'workloads/piec_op.hh',
             HERE/'piec_movement.hh',HERE/'piec_checkpoint.hh',HERE/'configs/piec_gemv.py']}

    def archive_binary(self,binary,label):
        if not binary.is_file():return None
        sha=digest(binary);directory=self.metadata/'binaries'/sha;directory.mkdir(parents=True,exist_ok=True)
        destination=directory/'gem5.opt'
        if destination.exists():
            if digest(destination)!=sha:raise RuntimeError('content-addressed preserved binary hash mismatch')
        else:
            temporary=directory/('gem5.opt.tmp.'+str(os.getpid()))
            shutil.copy2(binary,temporary)
            if digest(temporary)!=sha:temporary.unlink();raise RuntimeError('preserved binary copy hash mismatch')
            temporary.replace(destination)
        result=dict(label=label,source=str(binary),preserved=str(destination),sha256=sha,bytes=destination.stat().st_size)
        save(self.out/('preserved_'+label+'.json'),result)
        return result

    def command(self,name,cmd,cwd=None,marker=None):
        folder=self.out/name;folder.mkdir(parents=True,exist_ok=True)
        record=dict(name=name,command=list(map(str,cmd)),cwd=str(cwd or CAMPAIGN),
            start_epoch=time.time(),status='RUNNING',wall_cap_seconds=None)
        save(folder/'command.json',record)
        print('NATIVE_START '+name+' '+shlex.join(record['command']),flush=True)
        with (folder/'stdout.log').open('w') as log:
            result=subprocess.run(record['command'],cwd=cwd or CAMPAIGN,env=self.env,
                stdout=log,stderr=subprocess.STDOUT)
        record.update(returncode=result.returncode,elapsed_seconds=time.time()-record['start_epoch'])
        record['status']='PASS' if result.returncode==0 else 'FAIL'
        if marker and marker not in (folder/'stdout.log').read_text(errors='replace'):
            record['status']='FAIL';record['missing_success_marker']=marker
        save(folder/'command.json',record);self.records.append(record)
        print('NATIVE_END '+name+' '+record['status'],flush=True)
        if record['status']!='PASS':raise RuntimeError(name+' failed; see '+str(folder/'stdout.log'))
        return folder

    def git(self,*cmd,cwd=None):
        return subprocess.check_output(['git',*cmd],cwd=cwd or self.cache,text=True).strip()

    def verify_sources(self,tree):
        manifest=json.loads((HERE/'patches/manifest.json').read_text())
        for relative,expected in manifest.get('files',{}).items():
            actual=tree/relative
            if not actual.is_file() or digest(actual)!=expected:
                raise RuntimeError('research source hash mismatch: '+str(actual))
        modified=set(self.git('diff','--name-only',cwd=tree).splitlines())
        unexpected=modified-set(manifest.get('files',{}))
        if unexpected:raise RuntimeError('unrecorded simulator source changes: '+str(sorted(unexpected)))

    def doctor(self):
        if not (self.cache/'.git').exists():
            # mkdir created metadata only; clone into a temporary sibling first.
            staging=self.cache.with_name(self.cache.name+'-clone')
            if staging.exists():raise RuntimeError('clone staging exists: '+str(staging))
            self.command('clone',['git','clone','--no-checkout',URL,staging])
            self.command('fetch_pin',['git','-C',staging,'fetch','--depth','1','origin',PIN])
            self.command('checkout_pin',['git','-C',staging,'checkout','--detach',PIN])
            shutil.move(str(staging/'.git'),str(self.cache/'.git'))
            self.command('restore_pin',['git','-C',self.cache,'checkout',PIN,'--','.'])
            shutil.rmtree(staging)
        if self.git('rev-parse','HEAD')!=PIN:raise RuntimeError('cache HEAD differs from upstream.lock pin')
        if not PATCH.is_file():raise RuntimeError('research patch has not been frozen')
        if not (self.cache/'src/mem/piec_rowop.hh').exists():
            self.command('apply_research_source',['git','apply',PATCH],self.cache)
        self.verify_sources(self.cache)
        if not self.sim.exists():
            self.command('create_clean_worktree',['git','worktree','add','--detach',self.sim,PIN],self.cache)
        if self.git('rev-parse','HEAD',cwd=self.sim)!=PIN:raise RuntimeError('build worktree HEAD pin mismatch')
        info=dict(pin=PIN,cache=str(self.cache),build_worktree=str(self.sim),
            research_patch_sha256=digest(PATCH),compiler=shutil.which('g++'),
            compiler_version=subprocess.check_output(['g++','--version'],text=True).splitlines()[0],python=sys.version,
            build_jobs=self.a.build_jobs,wall_cap_seconds=None,
            source_fidelity='RESEARCH_EXTENSION_NOT_UPSTREAM_UNMODIFIED',
            baseline_build_receipt=str(self.sim/'.piec/initial_build.json'))
        save(self.out/'doctor.json',info)
        return info

    def build_environment(self):
        expected='4.11.1'
        local=self.metadata/'build_tools'
        legacy=REPO/'30_experiments/2026-10-27_pum_throughput_ber_request/third_party/build_tools'
        selected=None
        for candidate in (local,legacy):
            if not (candidate/'SCons').is_dir():continue
            env=dict(self.env);env['PYTHONPATH']=str(candidate)+os.pathsep+env.get('PYTHONPATH','')
            check=subprocess.run([sys.executable,'-c','import SCons;print(SCons.__version__)'],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            if check.returncode==0 and check.stdout.strip()==expected:selected=candidate;break
        if selected is None:
            local.mkdir(parents=True,exist_ok=True)
            self.command('bootstrap_pinned_scons',[sys.executable,'-m','pip','install','--disable-pip-version-check',
                '--no-deps','--no-compile','--target',local,'-r',HERE/'build-requirements.txt'])
            selected=local
        self.env['PYTHONPATH']=str(selected)+os.pathsep+self.env.get('PYTHONPATH','')
        result=dict(SCons_version=expected,SCons_path=str(selected),python=sys.version,
            requirements_sha256=digest(HERE/'build-requirements.txt'),
            bootstrap='python3 -m pip install --no-deps --no-compile --target CACHE/.piec/build_tools -r gem5/build-requirements.txt')
        save(self.out/'build_environment.json',result)
        return result

    def build(self):
        self.doctor()
        self.build_environment()
        print('NATIVE_WAIT_BUILD_LOCK '+str(self.cache/'.piec-build.lock'),flush=True)
        with (self.cache/'.piec-build.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            built=self.sim/'build/X86/gem5.opt'
            baseline=self.sim/'.piec/upstream-gem5.opt'
            applied=self.sim/'.piec/research-applied.patch'
            if not baseline.exists():
                if self.git('diff','--name-only',cwd=self.sim):raise RuntimeError('clean baseline worktree is modified before baseline preservation')
                if not built.exists():
                    self.command('build_upstream',[sys.executable,'-m','SCons','build/X86/gem5.opt','-j'+str(self.a.build_jobs),'--ignore-style'],self.sim)
                baseline.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(built,baseline)
                save(self.metadata/'upstream_build.json',dict(pin=PIN,binary=str(baseline),sha256=digest(baseline),
                    fidelity='UPSTREAM_UNMODIFIED',source_dirty=False,wall_cap_seconds=None))
            if applied.exists() and digest(applied)!=digest(PATCH):
                self.command('reverse_previous_research_patch',['git','apply','-R',applied],self.sim)
                applied.unlink()
            if not applied.exists():
                self.command('apply_build_extension',['git','apply',PATCH],self.sim)
                shutil.copy2(PATCH,applied)
            self.verify_sources(self.sim)
            previous=self.archive_binary(built,'previous_research_binary')
            self.command('build_research',[sys.executable,'-m','SCons','build/X86/gem5.opt','-j'+str(self.a.build_jobs),'--ignore-style'],self.sim)
            state=dict(pin=PIN,baseline_binary=str(baseline),baseline_sha256=digest(baseline),
                research_binary=str(built),research_binary_sha256=digest(built),
                research_patch_sha256=digest(PATCH),fidelity='EXTENDED_NATIVE_BINARY_NOT_YET_QUALIFIED',
                built_epoch=time.time(),build_jobs=self.a.build_jobs,wall_cap_seconds=None,
                previous_binary_preserved=previous)
            save(self.metadata/'native_build.json',state);save(self.out/'native_build.json',state)
        return state

    def compile_guest(self,name,source,upstream=False):
        binary=self.out/'guests'/name;binary.parent.mkdir(parents=True,exist_ok=True)
        include=self.sim/'tests/test-progs/cim/src'
        flags=[] if upstream else ['-DPIEC_MAT16_R1024=1']
        allocator=include/'cim_core.cpp'
        if upstream:
            saved=self.out/'upstream_allocator';saved.mkdir(exist_ok=True)
            for filename in ['cim_core.cpp','cim_core.h']:
                (saved/filename).write_text(self.git('show',PIN+':tests/test-progs/cim/src/'+filename))
            include=saved;allocator=saved/'cim_core.cpp'
        self.command('compile_'+name,['g++','-std=c++20','-O2','-static',*flags,
            '-I'+str(include),'-I'+str(CAMPAIGN/'workloads'),'-I'+str(HERE),
            source,allocator,'-o',binary])
        return binary

    def native(self,name,binary,marker,upstream=False,args=()):
        folder=self.out/name;folder.mkdir(parents=True,exist_ok=True)
        simbin=self.sim/('.piec/upstream-gem5.opt' if upstream else 'build/X86/gem5.opt')
        config=self.sim/'configs/cim/cim.py' if upstream else HERE/'configs/piec_gemv.py'
        # Full HugePage traces include every address translation. Keep them off
        # in workloads. Only the allocator control needs actual mapping evidence.
        rowop=getattr(self.a,'debug_rowop',False)
        hugepage=getattr(self.a,'debug_hugepage',False) or rowop
        mapping=name=='geometry_control'
        flags=(['HugePage'] if hugepage or mapping else [])+(['RowOp'] if rowop else [])
        trace=['--debug-flags='+','.join(flags),'--debug-file=native_debug.log'] if flags else []
        command=[simbin,'-d',folder,*trace,config,'--cmd',shlex.join([str(binary),*map(str,args)])]
        out=self.command(name,command,self.sim,marker)
        if mapping and not hugepage:
            raw=out/'native_debug.log';compact=out/'allocator_mapping.log'
            kept=[]
            with raw.open(errors='replace') as stream:
                for line in stream:
                    if any(s in line for s in ('Inserting entry for huge page','HugePagePoolRange','Mapped huge page pool')):
                        kept.append(line)
            if not any('Inserting entry for huge page' in line for line in kept):
                raise RuntimeError('actual allocator mapping evidence absent')
            compact.write_text(''.join(kept))
            save(out/'logging_policy.json',dict(policy='COMPACT_ALLOCATOR_MAPPING_ONLY',
                discarded_verbose_bytes=raw.stat().st_size,discarded_verbose_sha256=digest(raw),
                retained_file=compact.name,retained_bytes=compact.stat().st_size,retained_sha256=digest(compact)))
            raw.unlink()
        return out

    def validate(self):
        self.doctor()
        ledger_binary=self.out/'piec_event_ledger_host_control'
        self.command('compile_event_ledger_host_control',['g++','-std=c++17','-O2','-Wall','-Wextra','-Werror',
            '-I'+str(HERE/'native'),CAMPAIGN/'validation/piec_event_regression.cpp','-o',ledger_binary])
        self.command('event_ledger_host_control',[ledger_binary],marker='PIEC_EVENT_LEDGER_HOST_CONTROL_PASS')
        header_binary=self.out/'native_extension_test'
        self.command('compile_native_header_host_control',['g++','-std=c++17','-O2','-Wall','-Wextra','-Werror',
            '-I'+str(HERE/'native'),'-I'+str(HERE),CAMPAIGN/'validation/native_extension_test.cpp','-o',header_binary])
        self.command('native_header_host_control',[header_binary],marker='NATIVE_HEADER_HOST_CONTROL_PASS')
        if not (self.metadata/'native_build.json').exists():self.build()
        receipt=json.loads((self.metadata/'native_build.json').read_text())
        if receipt['research_patch_sha256']!=digest(PATCH):
            receipt=self.build()
        self.verify_sources(self.sim)
        if digest(self.sim/'build/X86/gem5.opt')!=receipt['research_binary_sha256']:
            raise RuntimeError('native binary differs from build receipt')
        baseline=self.compile_guest('upstream_control',CAMPAIGN/'workloads/upstream_control.cpp',True)
        self.native('upstream_control',baseline,'UPSTREAM_CONTROL_PASS',True)
        allocator_source=CAMPAIGN/'workloads/piec_allocator_validation.cpp'
        if not allocator_source.exists():
            allocator_source=CAMPAIGN/'build/allocator_native_control/piec_allocator_validation.cpp'
        allocator=self.compile_guest('piec_allocator_validation',allocator_source)
        out=self.native('geometry_control',allocator,'PIEC_ALLOCATOR_PASS')
        self.command('validate_geometry',[sys.executable,HERE/'geometry_validation.py','validate-native',
            '--stdout',out/'stdout.log','--mapping-log',out/('allocator_mapping.log' if (out/'allocator_mapping.log').exists() else 'native_debug.log'),
            '--geometry-config',out/'geometry_config.json','--output',out/'validated'])
        arithmetic=self.compile_guest('piec_arithmetic',CAMPAIGN/'workloads/piec_arithmetic.cpp')
        self.native('arithmetic_control',arithmetic,'PIEC_ARITHMETIC_PASS')
        movement_source=CAMPAIGN/'workloads/piec_movement.cpp'
        if movement_source.exists():
            movement=self.compile_guest('piec_movement',movement_source)
            movement_out=self.native('movement_control',movement,'PIEC_MOVEMENT_PASS')
            self.validate_movement_control(movement_out)
            self.features['LC_GB_functional_bitplanes']='EXTENDED_VERIFIED'
        checkpoint=self.compile_guest('piec_checkpoint',CAMPAIGN/'workloads/piec_checkpoint.cpp')
        checkpoint_out=self.native('checkpoint_control',checkpoint,'PIEC_CHECKPOINT_PASS')
        self.validate_checkpoint_control(checkpoint_out)
        self.features['controller_correction_capture_feedback_ring16']='EXTENDED_VERIFIED_CONTROLLER_MODEL_SERIAL_DDR_BATCH_BARRIER'
        self.features['fully_native_capture_and_corrector_queue']=False
        self.features['physical_DDR_capture_and_feedback_bursts']=True
        for key in list(self.features):
            if self.features[key]=='IMPLEMENTED_NOT_NATIVE_QUALIFIED' and key!='LC_GB_functional_bitplanes':
                self.features[key]='EXTENDED_VERIFIED'
        save(self.metadata/'native_validation.json',dict(status='PASS',patch_sha256=digest(PATCH),
            qualification_inputs=self.qualification_inputs(),
            artifact_dir=str(self.out),features=self.features,epoch=time.time()))
        save(self.out/'feature_matrix.json',self.features)

    def require_native_controls(self):
        validated=self.metadata/'native_validation.json'
        if not validated.exists() or json.loads(validated.read_text())['patch_sha256']!=digest(PATCH):
            raise UnsupportedNative('native controls must pass before GEMV')
        if json.loads(validated.read_text()).get('qualification_inputs')!=self.qualification_inputs():
            raise UnsupportedNative('native control source/config/driver changed; actual controls must pass again')
        receipt=json.loads((self.metadata/'native_build.json').read_text())
        self.verify_sources(self.sim)
        if digest(self.sim/'build/X86/gem5.opt')!=receipt['research_binary_sha256']:
            raise RuntimeError('native binary differs from qualified build receipt')
        return receipt

    def fixture(self,name):
        directory=self.a.fixtures.resolve()/name
        path=directory/'fixture_manifest.json'
        if not path.exists():raise RuntimeError('portable fixture manifest absent: '+str(path))
        manifest=json.loads(path.read_text())
        for filename,record in manifest['files'].items():
            actual=directory/filename
            if not actual.is_file() or actual.stat().st_size!=record['bytes'] or digest(actual)!=record['sha256']:
                raise RuntimeError('fixture file hash/size mismatch: '+str(actual))
        return directory,manifest,digest(path)

    def roi_stats(self,folder):
        sections=stats_sections(folder/'stats.txt')
        # The compiled guest resets statistics immediately before ROI, emits
        # exactly one explicit dump, then scores offline. Exit emits another.
        if len(sections)<2:raise RuntimeError('explicit ROI and exit stats sections are required')
        selected=sections[0]
        if selected.get('simTicks',0)<=0:raise RuntimeError('empty explicit ROI stats section')
        save(folder/'roi_stats.json',dict(selection='first explicit post-reset guest ROI dump',
            selected_section=0,sections=len(sections),stats=selected))
        return selected

    def lifecycle_snapshot(self,folder,stats,minimum_peak=0):
        """Require the final DRAIN ACK snapshot, not later background events."""
        prefix='system.mem_ctrl.dram.'
        required_zero=('piecDrainOutstandingDataEvents','piecDrainReadEntries','piecDrainWriteEntries',
            'piecDrainInternalReadPending','piecDrainLedgerBalance')
        values={}
        for name in required_zero:
            value=stats.get(prefix+name)
            if value!=0:raise RuntimeError('final DRAIN lifecycle imbalance/missing snapshot: '+name+'='+str(value))
            values[name]=value
        for name in ('piecDrainCommands','piecDrainChecks'):
            if stats.get(prefix+name)!=1:raise RuntimeError('final DRAIN must execute and validate exactly once inROI: '+name)
            values[name]=stats[prefix+name]
        peak=stats.get(prefix+'piecEventPeak')
        if peak is None or peak<=minimum_peak:raise RuntimeError('lifecycle event peak did not exercise required bound')
        for name in ('piecEventCreated','piecEventCompleted'):
            if not stats.get(prefix+name,0)>0:raise RuntimeError('lifecycle conservation instrumentation absent: '+name)
            values[name]=stats[prefix+name]
        values['piecEventPeak']=peak
        values['snapshot']='final DRAIN ACK; background refresh and later CPU traffic are excluded from zero-data assertions'
        save(folder/'lifecycle_validation.json',values)
        return values

    def control_result(self,folder,prefix):
        lines=[line[len(prefix):] for line in (folder/'stdout.log').read_text(errors='replace').splitlines() if line.startswith(prefix)]
        if len(lines)!=1:raise RuntimeError('expected exactly one structured native control result: '+prefix)
        result=json.loads(lines[0])
        if result.get('native_gem5') is not True:raise RuntimeError('native control backend label absent')
        return result

    def validate_movement_control(self,folder):
        result=self.control_result(folder,'PIEC_MOVEMENT_RESULT ');stats=self.roi_stats(folder)
        if (result.get('cases'),result.get('LC'),result.get('GB'))!=(8,4,4):raise RuntimeError('movement stress matrix incomplete')
        if (result.get('largest_command_read_bursts'),result.get('expected_read_bursts'),result.get('expected_write_bursts'))!=(1984,3408,1704):
            raise RuntimeError('movement stress matrix burst coverage differs from declared cases')
        expected={'piecLCCommands':4,'piecGBCommands':4,'piecMoveReadBursts':result['expected_read_bursts'],
            'piecMoveWriteBursts':result['expected_write_bursts']}
        for name,value in expected.items():
            if stats.get('system.mem_ctrl.dram.'+name)!=value:raise RuntimeError('native movement burst/command count mismatch: '+name)
        self.lifecycle_snapshot(folder,stats,1983)
        save(folder/'validated_control.json',dict(status='PASS_ACTUAL_NATIVE_LC_GB_OVER255_EVENT_CONTROL',result=result,expected=expected))

    def validate_checkpoint_control(self,folder):
        result=self.control_result(folder,'PIEC_CHECKPOINT_RESULT ');stats=self.roi_stats(folder)
        if (result.get('rounds'),result.get('offers'))!=(2,512):raise RuntimeError('full256-offer repeated-epoch control incomplete')
        if any(result.get(k)!=128 for k in ('pass','corrected','due','unmaterializable')):raise RuntimeError('checkpoint mixed outcome coverage incomplete')
        if result.get('expected_capture_bursts',0)//2<=65535:raise RuntimeError('checkpoint batch fails to exceed16-bit capture event limit')
        expected={'piecCheckpointBatches':2,'piecCheckpointOffers':512,'piecCheckpointCorrected':128,
            'piecCheckpointDue':128,'piecCheckpointUnmaterializable':128,
            'piecCheckpointCaptureBursts':result['expected_capture_bursts'],
            'piecCheckpointFeedbackBursts':result['expected_feedback_bursts']}
        for name,value in expected.items():
            if stats.get('system.mem_ctrl.dram.'+name)!=value:raise RuntimeError('native checkpoint event/outcome count mismatch: '+name)
        ring=stats.get('system.mem_ctrl.dram.piecCheckpointMaxRing')
        if ring is None or not 1<=ring<=16:raise RuntimeError('native checkpoint ring exceeds finiteQ16 or is absent')
        self.lifecycle_snapshot(folder,stats,65535)
        save(folder/'validated_control.json',dict(status='PASS_ACTUAL_NATIVE_FULL256_CAPTURE_FEEDBACK_EVENT_CONTROL',result=result,expected=expected))

    def gemv(self,binary,family,L,mode,inject=False):
        fixture,manifest,fixture_sha=self.fixture(family)
        M,N=manifest['M'],manifest['N']
        name='gemv_'+family+'_L'+str(L)+'_'+mode+('_SYNTHETIC_SINGLE' if inject else '')
        arguments=['--fixture',fixture,'--M',M,'--N',N,'--L',L,'--mode',mode]
        if inject:arguments.append('--inject-single-control')
        folder=self.native(name,binary,'PIEC_GEMV_RESULT ',args=arguments)
        lines=[line[len('PIEC_GEMV_RESULT '):] for line in (folder/'stdout.log').read_text(errors='replace').splitlines() if line.startswith('PIEC_GEMV_RESULT ')]
        if len(lines)!=1:raise RuntimeError('native guest must emit exactly one GEMV result')
        result=json.loads(lines[0])
        if (result.get('M'),result.get('N'),result.get('L'),result.get('mode'))!=(M,N,L,mode):raise RuntimeError('guest dimensions/mode differ from requested case')
        if result.get('status')!='PASS' or not result.get('golden_match') or result.get('backend')!='GEM5_EXTENDED_BITPLANE_AP_AAP' or result.get('native_gem5') is not True:
            raise RuntimeError('guest is not a successful actual native bitplane result')
        if mode!='M0_DATA_ONLY' and result.get('CHECK_golden_match') is not True:raise RuntimeError('CHECK golden validation absent')
        golden=list(struct.unpack('<'+'q'*M,(fixture/'golden.i64le').read_bytes()))
        if result.get('values')!=golden:raise RuntimeError('native output values differ from immutable independent golden')
        sys.path.insert(0,str(CAMPAIGN/'src'))
        import piec_dag
        dag=piec_dag.manifest(N=N,M=M,L=L)
        expected_checks=0 if mode=='M0_DATA_ONLY' else dag['checkpoint_nodes_entire_GEMV']
        if result.get('checkpoints')!=expected_checks:raise RuntimeError('actual checkpoint count differs from independently lowered DAG')
        if mode!='M0_DATA_ONLY':
            expected_keys=[[n['start'],n['terms']] for n in dag['checkpoint_graph']]
            if result.get('checkpoint_graph_keys')!=expected_keys:raise RuntimeError('actual checkpoint span keys differ from independent DAG')
        if result.get('valid_DATA_products')!=M*N:raise RuntimeError('native valid DATA product coverage mismatch')
        if result.get('final_DRAM_DRAIN_barriers')!=1:raise RuntimeError('native final DRAM drain barrier absent')
        stats=self.roi_stats(folder)
        def counter(name):return stats.get('system.mem_ctrl.dram.'+name)
        for field,guest in [('piecSignedMultiplies','multiply_commands'),('piecSignedAdds','add_commands'),('piecLCCommands','LC_MOV'),('piecGBCommands','GB_MOV')]:
            if counter(field)!=result[guest]:raise RuntimeError('native DDR command counter mismatch '+field)
        if counter('piecDrainCommands')!=1:raise RuntimeError('native backend final drain was not executed')
        self.lifecycle_snapshot(folder,stats)
        checked=mode in ('CHECK_ONLY_HEALTHY','P0_FULL')
        if counter('piecCheckpointOffers')!=(expected_checks if checked else 0):raise RuntimeError('native actual captured checkpoint coverage mismatch')
        if stats.get('system.mem_ctrl.dram.nrMaj3',0)<=0 or stats.get('system.mem_ctrl.dram.nrRowClones',0)<=0:
            raise RuntimeError('actual AP/AAP backend counters are absent')
        if bool(result.get('synthetic_symbol_controls'))!=inject:raise RuntimeError('synthetic scenario differs from requested declaration')
        record=dict(fixture=family,fixture_family=manifest['family'],fixture_manifest_sha256=fixture_sha,
            M=M,N=N,L=L,mode=mode,scenario='SYNTHETIC_SINGLE_SYMBOL_CONTROL' if inject else 'HEALTHY_P0',
            actual_gem5_exit_code=0,guest_sha256=digest(binary),native_binary_sha256=digest(self.sim/'build/X86/gem5.opt'),
            result=result,output_sha256=digest(folder/'stdout.log'),ROI_stats_sha256=digest(folder/'roi_stats.json'),
            ROI_stats_section=0,actual_checkpoints=expected_checks,checkpoint_graph_sha256=dag['graph_shape_sha256'],
            backend='GEM5_EXTENDED_BITPLANE_AP_AAP',movement='SERIAL_DDR_TRANSACTION_MODEL',
            capture='DDR_BURSTS_WITH_CONTROLLER_MODEL_BATCH_BARRIER' if checked else 'BYPASS',
            fully_native_capture=False,whole_top_rtl_equivalent=False,silicon_calibrated=False,
            path=str(folder),ROI_sim_ticks=stats['simTicks'],ROI_sim_seconds=stats.get('simSeconds'),
            ROI_CPU_cycles=stats.get('system.cpu.numCycles'))
        save(folder/'result.json',record);self.gemv_cases.append(record)
        save(self.out/'gemv_cases.json',self.gemv_cases)
        return record

    def smoke(self):
        self.require_native_controls()
        if not (CAMPAIGN/'workloads/piec_gemv.cpp').exists():raise UnsupportedNative('Stage C GEMV guest source is OPEN')
        binary=self.compile_guest('piec_gemv',CAMPAIGN/'workloads/piec_gemv.cpp')
        for L in (4,8,12):
            for mode in ('M0_DATA_ONLY','M1_MATCHED_CHECK_COMPUTE_BYPASS','CHECK_ONLY_HEALTHY','P0_FULL'):
                self.gemv(binary,'smoke',L,mode)
            self.gemv(binary,'smoke',L,'P0_FULL',True)
        self.features['row_lifetime_full_GEMV']='EXTENDED_VERIFIED_SMALL_GEMV_ONLY'
        save(self.metadata/'native_smoke.json',dict(status='PASS',patch_sha256=digest(PATCH),
            guest_source_sha256=digest(CAMPAIGN/'workloads/piec_gemv.cpp'),gemv_inputs=self.gemv_inputs(),
            qualification_inputs=self.qualification_inputs(),artifact_dir=str(self.out),cases=len(self.gemv_cases)))

    def full(self):
        self.require_native_controls()
        smoke=self.metadata/'native_smoke.json'
        if not smoke.exists() or json.loads(smoke.read_text())['patch_sha256']!=digest(PATCH):
            raise UnsupportedNative('all declared small native modes and synthetic feedback controls must pass first')
        if json.loads(smoke.read_text())['guest_source_sha256']!=digest(CAMPAIGN/'workloads/piec_gemv.cpp'):
            raise RuntimeError('GEMV source changed after native smoke')
        if json.loads(smoke.read_text()).get('gemv_inputs')!=self.gemv_inputs() or json.loads(smoke.read_text()).get('qualification_inputs')!=self.qualification_inputs():
            raise RuntimeError('GEMV headers/config/native control inputs changed after native smoke')
        _,manifest,_=self.fixture('fullrange')
        if (manifest['M'],manifest['N'])!=(4096,4096):raise RuntimeError('primary fullrange fixture must be actual4096x4096')
        binary=self.compile_guest('piec_gemv',CAMPAIGN/'workloads/piec_gemv.cpp')
        modes=('M0_DATA_ONLY','M1_MATCHED_CHECK_COMPUTE_BYPASS','CHECK_ONLY_HEALTHY','P0_FULL')
        for L in (4,8,12):
            for mode in modes:self.gemv(binary,'fullrange',L,mode)
        # Independent fixed cancellation and non-divisible boundary families
        # keep their real declared dimensions; they never substitute for4K².
        for family in ('cancellation','tail'):
            for L in (4,8,12):self.gemv(binary,family,L,'P0_FULL')
        required={(L,mode) for L in (4,8,12) for mode in modes}
        complete={(r['L'],r['mode']) for r in self.gemv_cases if r['fixture']=='fullrange' and r['M']==4096 and r['N']==4096}
        if complete!=required:raise RuntimeError('required full-size matrix is incomplete')
        self.actual_full_GEMV_completed=True
        self.features['row_lifetime_full_GEMV']='EXTENDED_VERIFIED_ACTUAL4096x4096_WITH_DECLARED_MODELS'
        save(self.out/'contract_status.json',dict(actual_full_GEMV_completed=True,full_A_to_F_contract_completed=False,
            status='NATIVE_GEMV_MATRIX_COMPLETED_WITH_OPEN_RESEARCH_GATES',
            open_gates=['Saved historical fault outcomes not compatible with new AP/AAP graph; OPEN_UNSUPPORTED, not newly injected BER',
                'LC/GB selection and bus circuits lack silicon calibration; explicit serial DDR MODEL',
                'Controller capture/feedback queue and batch publication are MODEL, not whole-top RTL equivalence',
                'Saved trace/g sensitivity and physical area are outside this native execution matrix']))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('doctor','build','validate','smoke','full'))
    p.add_argument('--output',type=Path,required=True);p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--build-jobs',type=int,default=2)
    p.add_argument('--fixtures',type=Path,default=Path(os.environ.get('PIEC_FIXTURE_ROOT',CAMPAIGN/'fixtures')))
    p.add_argument('--debug-rowop',action='store_true',help='opt-in verbose RowOp and HugePage diagnostic traces; disabled by default')
    p.add_argument('--debug-hugepage',action='store_true',help='opt-in per-address HugePage trace; workloads are quiet by default')
    a=p.parse_args()
    if not 1<=a.build_jobs<=63:p.error('build-jobs must be1..63')
    d=Driver(a);start=time.time();rc=0;error=None
    try:getattr(d,a.mode)()
    except UnsupportedNative as exc:rc=78;error=str(exc);print('NATIVE_BLOCKED '+error,file=sys.stderr,flush=True)
    except Exception as exc:rc=2;error=str(exc);print('NATIVE_FAILED '+error,file=sys.stderr,flush=True)
    save(d.out/'feature_matrix.json',d.features)
    save(d.out/'receipt.json',dict(mode=a.mode,status='PASS' if rc==0 else ('BLOCKED' if rc==78 else 'FAILED'),returncode=rc,
        error=error,elapsed_seconds=time.time()-start,source_pin=PIN,wall_cap_seconds=None,
        actual_commands=d.records,feature_matrix=d.features,gemv_cases=d.gemv_cases,
        actual_full_GEMV_completed=d.actual_full_GEMV_completed,full_A_to_F_contract_completed=False))
    return rc

if __name__=='__main__':raise SystemExit(main())
