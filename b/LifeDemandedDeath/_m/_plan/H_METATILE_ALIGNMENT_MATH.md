# H metatile alignment math

## Coordinate frame and requested child IDs

Hat vertices use the triangular-lattice embedding

\[
  (q,r)\mapsto(x,y)=(q+r/2,\;r\sqrt3/2).
\]

The recursive center of the standalone Hat is the selected Kite center
\(c=(1,0)\). Figure 4.1's H placements, listed in source-label order, are:

| Source Hat | Rigid pose |
| --- | --- |
| H1 | \(P_1(p)=R_{240^\circ}M_xp+(6,2\sqrt3)\) |
| H2 | \(P_2(p)=p+(3,3\sqrt3)\) |
| H3 | \(P_3(p)=p+(6,0)\) |
| H4 | \(P_4(p)=R_{240^\circ}p+(3,\sqrt3)\) |

Here \(R\) is counter-clockwise rotation and \(M_x(x,y)=(x,-y)\). The explicit
ID mapping in the design is H4→H0, H3→H1, H2→H2, H1→H3. The Blender scene
preserves this order: **H4, H3, H2, H1**. No child is scaled.

## Align H4's complete outline

For H4,

\[
  P_4(c)=R_{240^\circ}(1,0)+(3,\sqrt3)
         =(5/2,\sqrt3/2)=c_4.
\]

The standalone Hat uses the verified local offset \(a=(-1/2,0)\). Apply one
rigid transform to the whole cluster:

\[
  G(q)=a+R_{120^\circ}(q-c_4).
\]

Then for every Hat vertex \(p\),

\[
  G(P_4(p))
    =a+R_{120^\circ}(R_{240^\circ}(p-c))
    =a+p-c
    =p-(3/2,0).
\]

That is the standalone Hat outline's coordinate transform. The same \(G\) is
applied to H1, H2, and H3; it is **not** applied independently to each child.
H4 stays at Z=-1, while the standalone Hat and its Kite detail stay at Z=0.
No bounding-box or parent-polygon center is used.

## Important rule conflict in the design text

The same `.md` also says to select the child nearest the arithmetic mean of
immediate recursive child centers. Applying that calculation to the Figure 4.1
poses above gives centers H1 `(5.5, 2.598076)`, H2 `(4, 5.196152)`, H3 `(7, 0)`,
H4 `(2.5, 0.866025)`, mean `(4.75, 2.165064)`, and squared distances
H1 `0.75`, H2 `9.75`, H3 `9.75`, H4 `6.75`. That calculation selects H1, not
the explicit H4→H0 mapping. Since your latest direction and the explicit ID
mapping identify the blue H4 child as the one the outline must cover, this
scene follows H4→H0 and records the center-mean discrepancy rather than
silently moving H0 to a different child.

## Observed checks

- Four children, each unit scale; H1 is the only reflected source Hat.
- H0 versus standalone Hat outline in XY: maximum boundary error is at
  floating-point roundoff (about `2e-15` in the saved scene).
- No child-interior overlaps; recovered union area equals the sum of Hat areas
  within floating-point tolerance.
- [`hat_outline_over_H0.png`](./hat_outline_over_H0.png) hides the Kite meshes
  and other children to show the standalone outline over the blue H0 fill.
  [`hat_metatile_clear.png`](./hat_metatile_clear.png) shows all four whole Hats.

The supplied oblique viewport image cannot show XY coincidence directly: the
Z=0 and Z=-1 objects project to different screen positions from a non-top-down
view. The top-down comparison removes that projection effect.
