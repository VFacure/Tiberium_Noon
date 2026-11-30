"""C-47: dependency order of a SAGE stream.

The TW loader resolves an asset's imports while it loads the stream, in stream order: an import of an asset that comes LATER in the same
stream is left NULL. TwBuild always writes dependencies first (0 forward references in every compiled stream), but the incremental merges
since B-08 appended their NEW assets at the end, after the assets that import them (683 forward references in the 0.1.12 stream). That is
the cause of the C-47 crash: the AI crawler command set's last entry, Command_ConstructNODAirSupport (appended by B-13), loads as NULL and
the AI's build-list walk dereferences it.

    dependency_order(assets) -> the same assets, every asset after all the same-stream assets it references; otherwise the input order is kept
    forward_refs(assets)     -> [(asset, referenced later asset)], must be [] for a stream the game can load completely
"""


def _k(r):
    return (int(r[0]), int(r[1])) if not isinstance(r[0], str) else (int(r[0], 16), int(r[1], 16))


def _key(a):
    return (int(a['type_id'], 16), int(a['instance_id'], 16))


def forward_refs(assets):
    pos = {_key(a): i for i, a in enumerate(assets)}
    out = []
    for i, a in enumerate(assets):
        for r in a['references']:
            j = pos.get(_k(r))
            if j is not None and j > i:
                out.append((a['name'], assets[j]['name']))
    return out


def dependency_order(assets):
    by = {_key(a): a for a in assets}
    done, onstack, out = set(), set(), []

    def visit(a):
        k = _key(a)
        if k in done:
            return
        assert k not in onstack, ('reference cycle in the stream', a['name'])
        onstack.add(k)
        for r in a['references']:
            d = by.get(_k(r))
            if d is not None and _key(d) != k:
                visit(d)
        onstack.discard(k); done.add(k); out.append(a)

    import sys
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 100000))
    for a in assets:
        visit(a)
    assert len(out) == len(assets)
    return out
