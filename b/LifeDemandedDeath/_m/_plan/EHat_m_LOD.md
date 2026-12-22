#Levels of details and usage

## mz3 Highest detail level
### 000pea.png
### finest tile in the hierarchy
### fingernail, pea, or small button
### small everyday textures and seams
### whole viewport est 1 square centimeter
Zoom ID,Level Name,Encoding,Approx. Scale (micro-kite~1 cm)
Z-3,micro-kite (inner kiteInKite),4-bit mask,~1 cm

## mz2 Close-up detail
### 001coin.png
### coin, bottle cap, or walnut
### large insect, matchbox, or small pastry
### whole viewport est 16 square centimeters
Zoom ID,Level Name,Encoding,Approx. Scale (sub-kite~4 cm,micro-kite~1 cm)
Z-2,sub-kite (outer kiteInKite),4-bit mask,~4 cm

## mz1 Hand-scale detail
### 002Hand.png
### hand span, saucer, or paperback book
### tablet, open notebook, or small plate
### whole viewport est 0.026 square meters
Zoom ID,Level Name,Encoding,Approx. Scale (kiteInHat~16 cm,sub-kite~4 cm)
Z-1,kite (kiteInHat),3-bit mask,~16 cm

## z0 Hat has est 45 cm between them. Position of objects here
### 003screen.png
### Seat-scale detail
### laptop screen, chair seat, or small tabletop
### whole viewport est 0.2 square meters
Zoom ID,Level Name,Encoding,Approx. Scale (Hat~45 cm,kiteInHat~16 cm)
Z0,hat (hatInMeta leaf),2-bit mask,~45 cm

## pz1 Human-scale detail
### 004guitar.png
### desk height, guitar, or small child
### whole viewport est 1 square meter
Zoom ID,Level Name,Encoding,Approx. Scale (meta~1 m,Hat~45 cm)
Z1,meta (s0 / lo4 mod 6),div/mod 6,~1 m

## pz2 Room-scale detail
### 005minimorris.png
### ceiling height, car length, or small kitchen
### whole viewport est 9 square meters
Zoom ID,Level Name,Encoding,Approx. Scale (super-1~3 m,meta~1 m)
Z2,super-1 (s1),div/mod 6,~3 m

## pz3 House-scale detail
### 006parkingarea.png
### two-storey house, bus, or garden plot
### whole viewport est 64 square meters
Zoom ID,Level Name,Encoding,Approx. Scale (super-2~8 m,super-1~3 m)
Z3,super-2 (s2),div/mod 6,~8 m

## pz4 Building-scale detail
### 007parkinghouseroof.png
### tennis court length, large house, or row of trees
### whole viewport est 400 square meters
Zoom ID,Level Name,Encoding,Approx. Scale (super-3~20 m,super-2~8 m)
Z4,super-3 (s3),div/mod 6,~20 m

## pz5 Block-scale detail
### 008apartmentblock.png
### Olympic pool length, football pitch width, or apartment block
### whole viewport est 2,500 square meters
Zoom ID,Level Name,Encoding,Approx. Scale (super-4~50 m,super-3~20 m)
Z5,"super-4 (s4, hi15 entry)",div/mod 6,~50 m

## pz6 Neighbourhood detail
### 009cityblock.png
### city block, skyscraper, or small park
### whole viewport est 2 hectares
Zoom ID,Level Name,Encoding,Approx. Scale (super-5~140 m,super-4~50 m)
Z6,super-5 (s5),div/mod 6,~140 m

## pz7 District detail
### 010cityblock.png
### several blocks, campus, or rail yard
### whole viewport est 16 hectares
Zoom ID,Level Name,Encoding,Approx. Scale (super-6~400 m,super-5~140 m)
Z7,super-6 (s6),div/mod 6,~400 m

## pz8 Kilometre-scale detail
### 011towncentre.png
### small town centre, campus, or airfield
### whole viewport est 1 square kilometer
Zoom ID,Level Name,Encoding,Approx. Scale (super-7~1,000 m,super-6~400 m)
Z8,super-7 (s7),div/mod 6,~1,000 m

## pz9 Town detail
### 012town.png
### airport, town, or large park
### whole viewport est 6.25 square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-8~2.5 km,super-7~1,000 m)
Z9,super-8 (s8),div/mod 6,~2.5 km

## pz10 City detail
### 013smallisland.png
### city district, large lake, or small island
### whole viewport est 44 square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-9~6.667 km,super-8~2.5 km)
Z10,super-9 (s9),div/mod 6,~6.667 km

## pz11 Metro detail
### 014coastline.png
### metropolitan area, island, or coastline
### whole viewport est 324 square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-10~18 km,super-9~6.667 km)
Z11,super-10 (s10),div/mod 6,~18 km

## pz12 County detail
### 015county.png
### county, small country, or large city region
### whole viewport est 2,200 square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-11~47 km,super-10~18 km)
Z12,super-11 (s11),div/mod 6,~47 km

## pz13 Region detail
### 016province.png
### small nation, province, or sea basin
### whole viewport est 14,400 square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-12~120 km,super-11~47 km)
Z13,super-12 (s12),div/mod 6,~120 km

## pz14 Country detail
### 017region.png
### large country or regional landmass
### whole viewport est 102,000 square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-13~320 km,super-12~120 km)
Z14,super-13 (s13),div/mod 6,~320 km

## pz15 Subcontinental detail
### 018subcontinent.png
### subcontinent, large nation, or ocean basin
### whole viewport est 720,000 square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-14~850 km,super-13~320 km)
Z15,super-14 (s14),div/mod 6,~850 km

## pz16 Continental detail
### 019continent.png
### continent, ocean basin, or satellite view
### whole viewport est 4.9 million square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-15~2,222 km,super-14~850 km)
Z16,super-15 (s15),div/mod 6,~2,222 km

## pz17 Intercontinental detail
### 020hemisphere.png
### hemisphere, major ocean, or satellite view
### whole viewport est 36 million square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-16~6,000 km,super-15~2,222 km)
Z17,super-16 (s16),div/mod 6,~6,000 km

## pz18 Planetary detail
### 021globe.png
### Earth-sized world or global satellite view
### whole viewport est 225 million square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-17~15,000 km,super-16~6,000 km)
Z18,super-17 (s17),div/mod 6,~15,000 km

## pz19 Orbital detail
### 022stretched.png
### Earth's circumference, planetary system, or deep-space view
### whole viewport est 1.6 billion square kilometers
Zoom ID,Level Name,Encoding,Approx. Scale (super-18~40,000 km,super-17~15,000 km)
Z19,"super-18 (s18, top superhat)",div/mod 6,~40,000 km
