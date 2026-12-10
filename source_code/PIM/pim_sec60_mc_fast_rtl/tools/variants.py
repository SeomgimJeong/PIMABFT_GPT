"""Named, reproducible elaboration configurations for matched comparisons."""
def parameters(corrector=1, narrow=1, early=0, pipe=0, zero=0, leaf=0, short=0):
    return dict(CORRECTOR=corrector, NARROW=narrow, EARLY_READ=early,
                MATCH_PIPE=pipe, REGISTER_ZERO=zero, LEAF_CSA=leaf, SHORT_SUM=short)

VARIANTS = {
    'serial': parameters(corrector=0,narrow=0),
    'parallel43': parameters(narrow=0),
    'parallel38': parameters(),
    'early38': parameters(early=1),
    'pipe38': parameters(pipe=1),
    'earlypipe38': parameters(early=1,pipe=1),
    'zero-reg': parameters(zero=1),
    'csa38': parameters(early=1,leaf=1),
    'short38': parameters(early=1,short=1),
    'short-csa38': parameters(early=1,leaf=1,short=1),
    'short-csa-zero38': parameters(early=1,leaf=1,short=1,zero=2),
}
