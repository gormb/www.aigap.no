# H metatile alignment math

## Coordinate conventions

Hat vertices use the canonical lattice embedding

\[
  (q,r) \mapsto (x,y) = (q+r/2,\;r\sqrt3/2).
\]

The Hat's recursively selected Kite center in this coordinate frame is
\(c=(1,0)\). A lattice translation \((a,b)\) therefore becomes the Cartesian
translation \((a+b/2,\;b\sqrt3/2)\). All transforms below are rigid; reflection
is allowed, scaling is not.

## Four source Hat poses

Before recentering the H cluster, its four source Hat poses, in the requested
ID order, are:

| Child ID | Source Hat | Pose |
| --- | --- | --- |
| `H_meta_Hat_00` | H4 | \(P_4(p)=R_{240^\circ}p+(3,\sqrt3)\) |
| `H_meta_Hat_01` | H3 | \(P_3(p)=p+(6,0)\) |
| `H_meta_Hat_02` | H2 | \(P_2(p)=p+(3,3\sqrt3)\) |
| `H_meta_Hat_03` | H1 | \(P_1(p)=R_{240^\circ}M_xp+(6,2\sqrt3)\) |

Here \(R_\theta\) is the usual counter-clockwise rotation and
\(M_x(x,y)=(x,-y)\). The determinant of each linear part is \(+1,+1,+1,-1\),
respectively, so every child preserves unit scale (H1 is reflected).

## Align H0's *whole outline*, not just its anchor

For the H4 pose,

\[
  P_4(c)=R_{240^\circ}(1,0)+(3,\sqrt3)
         =(5/2,\sqrt3/2)=c_4.
\]

The standalone Blender Hat's requested XY anchor is \(a=(-1/2,0)\), due to the
manually verified shared local X offset. First translate the cluster so
\(P_4(c)\) lands at \(a\), then rotate the *entire* cluster by +120 degrees
about \(a\):

\[
  T(p)=P_4(p)-c_4+a=R_{240^\circ}(p-c)+a,
\]
\[
  G(T(p))=a+R_{120^\circ}(T(p)-a)
         =a+R_{360^\circ}(p-c)
         =p-c+a.
\]

Thus H0's transformed vertices are exactly the standalone Hat's vertices,
which use \(p-c+a=p-(3/2,0)\). The same rigid transform \(G\) is applied to
H1, H2, and H3, preserving their relative tiling. Their scene Z is -1; the
standalone Kite detail remains at Z=0.

## Observed checks

- Four Hat children; scales are all 1. H1's reflection is the only negative determinant.
- H0 maximum corresponding-vertex error: `2.26e-15` in Blender and
  `2.55e-15` in the browser geometry data (floating-point roundoff).
- Four-child area sum: `55.42562584220408`; recovered union area:
  `55.42562584220407`; difference: `7.11e-15`.
- The screenshot supplied with the report is an oblique view. A Z separation
  projects to a screen-space offset in an oblique view even when XY is identical.
  [`hat_alignment_topdown.png`](./hat_alignment_topdown.png) isolates the Kite
  detail and the projected H0 outline to make the XY comparison directly visible.
  [`hat_metatile_clear.png`](./hat_metatile_clear.png) shows the four whole-Hat
  children without the standalone Hat being projected on top as an extra child.

These are explicit transform and polygon-union checks, not a formal exact
arithmetic proof of the entire recursive substitution system.
