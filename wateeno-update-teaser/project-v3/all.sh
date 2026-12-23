(for s in g b e; do bv/bin/python sc.py $s .7 12 fr all; done > r1.log 2>&1)&
(for s in f d c a; do bv/bin/python sc.py $s .7 12 fr all; done > r2.log 2>&1)&
wait; ls fr | wc -l
