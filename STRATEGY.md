# Strategy

The judge is an AI that compares puppy images pairwise and picks the cuter
one at first glance, weighing (1) cuteness at first glance, (2) craft,
(3) originality, (4) fit to the theme. So the entry optimises for the
instant "aww": one big, centred, front-facing puppy face filling most of
the frame, with the classic cute signals turned up — oversized glossy eyes
with white highlights, a small pink nose, tongue sticking out, blush
cheeks, floppy ears, and a little red bow.

Craft: a warm cream-to-peach gradient background, soft ground shadow,
hearts and sparkles as light decoration that never competes with the puppy,
and clean antialiased vector shapes (no text — the puppy should speak for
itself). Originality comes from the hand-drawn cartoon style: a sitting
puppy with toe-bean paws and a curled tail, drawn entirely with code
(scanline ellipses, rotated ellipses, polygons, bezier smile, hand-built
PNG encoder, stdlib only).

The program is deterministic and dependency-free, so the graded runs
reproduce the exact image verified locally.
