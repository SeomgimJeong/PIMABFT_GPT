"""Matched high-frequency architecture candidates; canonical max-8 coefficients."""
def parameters(kind=2, block=6, leaf=1, reduce=1, match=1, early=1):
    return dict(ADDER_KIND=kind, ADDER_BLOCK=block, LEAF_PIPE=leaf,
                REDUCE_PIPE=reduce, MATCH_PIPE=match, EARLY_READ=early)

VARIANTS = {
    'native-flat': parameters(kind=0,leaf=0,reduce=0,match=0),
    'csla-flat': parameters(kind=1,leaf=0,reduce=0,match=0),
    'prefix-flat': parameters(leaf=0,reduce=0,match=0),
    'csla-leaf': parameters(kind=1,reduce=0),
    'prefix-leaf': parameters(reduce=0),
    'csla-reduce': parameters(kind=1,leaf=0),
    'prefix-reduce': parameters(leaf=0),
    'csla-pipe': parameters(kind=1),
    'prefix-pipe': parameters(),
    'csla8-pipe': parameters(kind=1,block=8),
    'prefix-pipe-m0': parameters(match=0),
    'prefix-pipe-late': parameters(early=0),
}
