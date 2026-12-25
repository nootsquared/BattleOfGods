"""One look per area. The rule: turn your head anywhere on the map and you can say what you are next to, without knowing its name.
PLACE: name -> landmark word, which kit it belongs to (g giant, p plants, s stone, a air, l landmarks), what it is and where (map metres), ground kind, ground colours A and B, wall kind, wall colour, green on the wall 0..1, plants and small things that grow ONLY here.
Ground kinds: 0 grass 1 flagstones 2 sand and boards 3 fallen leaves and petals 4 his skin, cracked stone 5 deep moss 6 ploughed earth 7 pebbles. Wall kinds: 0 field stone 1 brick 2 slate, thin layers 3 bare earth with roots 4 his skin 5 pale chalk 6 timber palisade 7 bone.
Colours are sRGB hex."""
PLACE={
 "Landing":("the ship","L1","the ship they came in, run aground on the lip of the ground behind them (0,-101): striped blue and white sail, a ram's head prow 9 m high leaning out over the hollow, broken oars and boards on the floor",2,"#cdb98a","#b39a68",6,"#7a5b3d",.15,"dune grass, driftwood, coils of rope"),
 "Meadow":("the helmet","L2","his helmet, rolled off and half sunk in the mound between Cleft and Narrow (1.5,-54), 11 m tall, bronze gone green, eye holes looking south at the attackers",0,"#b8a743","#8f9a3a",0,"#a79a78",.35,"waist-high golden grass on the banks, red poppies"),
 "Orchard":("the oranges","p","round orange trees heavy with fruit, the oldest (-52,-66) twice as big with a ladder in it; the stone olive press is already the low cover at (-63,-54)",3,"#e9d9c4","#7f9a45",5,"#cfc4a4",.3,"white blossom on the ground, oranges rolling loose"),
 "Wrist":("the shackle","L2","a bronze shackle gone green round his wrist: a band 2.5 m wide arching over the path at y -20 from bank to bank (nothing lower than 4.8 m over the path), three broken links as thick as a man on the east bank",4,"#a9a294","#8d8779",4,"#a09a8d",.1,"rust-red creeper on the bronze"),
 "Cuff":("the nest","p","a stork's nest 5 m wide with three speckled eggs on the south-west bank (-76,-36), feathers everywhere",3,"#c9b48a","#a58a5c",3,"#8a6a48",.1,"reeds, white feathers"),
 "Palm":("the fingers, the ring, the lion","g+s","four stone fingers on the west side, a gold ring with a red stone on the third, the thumb south-east; palm lines run through the floor and red flowers grow in them; the stone lion at (-51,8)",4,"#c2b8a3","#aaa08c",4,"#b7ad98",.08,"red carnations only in the palm lines"),
 "Fingertips":("the ribbons","L1","hundreds of prayer ribbons, white and coral, on a line of bare poles along the outer lip x -92",7,"#d9d4c8","#bdb6a6",5,"#ddd5c2",.05,"wind-bent small pines on the outer bank"),
 "Elbow":("the fountain","s","the wall fountain at (-37,1.3), water running; jade green tiles round it",1,"#8f9a94","#77827c",0,"#8b938c",.45,"ferns and dripping moss"),
 "Steps":("the blue stairs","s","glazed tiles, deep blue with white fishes, on every riser",1,"#2f5f96","#e8e4d6",1,"#2f5f96",.1,"none"),
 "Forearm":("the spear","L2","a broken bronze spear standing in his arm at (-27,25) on the north bank, 16 m tall, torn red pennant: seen from half the map",4,"#b3a68d","#96876c",4,"#a89c84",.1,"red heather round the wound"),
 "Eye":("the eye","g","his closed eye on the north-west side, lid and lashes 7 m wide, one gold tear running down the cheek",4,"#d3c9b4","#bdb29b",4,"#c9bfa9",.0,"tiny white daisies along the lashes"),
 "Temple":("the crown","L2","his crown, slipped off: a ring of tall bronze-green points leaning on the west bank by (-21,37), 6 m high",3,"#6f8f7a","#4f7264",4,"#b0a68f",.15,"laurel, gold leaves on the ground"),
 "Cleft":("the bells","L1","seven bronze bells of different sizes under the roof, ropes hanging at the walls",1,"#5d6470","#4a505c",2,"#4d5561",.1,"none: dark, cool, slate"),
 "Narrow":("the lanterns","L1","red paper lanterns on lines across the whole length, warm light",1,"#b0603f","#94492f",1,"#a4573a",.05,"none: warm red brick"),
 "Basin":("the bridge, the wheel, the sundial, the willow","L1+p+s","four things so every corner of the big middle differs. Red wooden bridge in the middle (0,-17). Water wheel 7 m tall at the west end of the stream (-18.5,-17), turning. North: the sundial (0,-1). North-east: the willow, its curtain is the hedge (6,1)-(10,2.5). South: the altar, the Lycian tomb and the fallen capital",0,"#6fa045","#588a3a",0,"#9aa08c",.6,"water lilies, yellow iris at the stream, short bright grass"),
 "Stream":("the water","a","knee-deep turquoise water, pale pebbles",7,"#cfd8b8","#8fb09a",5,"#a9b8a2",.2,"lily pads"),
 "Burrow":("the mushrooms","p","pale blue glowing mushrooms, some as tall as a man, on both walls and hanging from the roots above",5,"#3f4a3a","#2e3a34",3,"#4a382c",.1,"black soil, thick roots"),
 "Jaw":("the teeth","g","you walk between his teeth, big as doors, and over his tongue",5,"#a84a4a","#8a3a40",4,"#9c6a62",.0,"dark red moss, mist"),
 "Nape":("the braid, the owl","g+L2","his stone hair in one braid as thick as a house coming over the west bank (-18,46), held by a silver ring 4 m wide (L2 makes the ring); the stone owl at (-7,43)",0,"#4d7d74","#3b665f",4,"#6d6a66",.25,"dark blue-green ivy falling like hair, white moths"),
 "Shoulder":("the pauldron","L2","his bronze shoulder plate, a ridged dome 14 m across over the south bank (25,-13)",4,"#b58a4e","#96703c",4,"#a0803f",.05,"none: bronze and orange lichen"),
 "Collar":("the beads","L2","his necklace: turquoise beads 2.5 m across on a gold cord lying along the top of the west bank x 28",4,"#b9c4bd","#9aaaa4",4,"#a7b0a8",.05,"none"),
 "Back steps":("the arrows","L2","nine arrows as long as ships' masts stuck in his back along the east side (42,44), yellow feathers",4,"#a39a86","#8c826d",4,"#978d79",.2,"yellow broom"),
 "Trellis":("the vines, the press","p+L1","rows of vines with purple grapes; a wooden screw press 7 m tall on the south-east bank (70,-73)",6,"#a2583c","#7f4230",6,"#6e4a34",.35,"purple grapes, terracotta pots"),
 "Hip":("the buckle","L2","his belt buckle, a square bronze plate 9 m high with a bull's head, leaning on the east bank at (81,-12)",4,"#8f8377","#6f655b",4,"#7d7268",.2,"dark leather belt running up the bank, thistles"),
 "Shrine":("the stag","L1","a white stone stag with gilded antlers, 5 m with its plinth, on the south bank (82,-31), candles all round the altar at (82,-23)",1,"#e2dccb","#c6bda6",5,"#e6dfcd",.05,"white candles, white lilies"),
 "Lych":("the raven","L1","a black stone raven 4.5 m tall with spread wings on the north bank over the gate (41,-28), iron railings along both lips",1,"#5b5f5c","#474b49",0,"#50534f",.5,"dead ivy, crows"),
 "Ribs":("the heart","g","his heart, a dark red stone 5 m across with gold cracks, hung by roots over the north bank side of Ribs (68,34), above 6 m, beating slowly; seen from everywhere in Ribs",5,"#5d4a78","#6d5a48",7,"#cfc2a4",.1,"violet crocus, thin grey grass"),
 "Marrow":("the honey","p","inside the bone the walls are honeycomb, wild bees, honey dripping",4,"#e0a13c","#c4832b",7,"#d79a3f",.0,"none: everything amber"),
 "Spine":("the backbone","g","four vertebrae taller than a man stand in a row, wings of bone",7,"#e6dfcb","#cdc4ab",7,"#e0d7bf",.05,"blue irises between them"),
 "Blade":("the harp","L1","his shoulder blade has strings across the hole in it: a harp 10 m high on the north-east bank (54,63), it hums in the wind",0,"#7a9a86","#63826f",7,"#d8cfb7",.2,"blue-grey fescue"),
 "Vein":("the red crystals","L1","veins of red crystal in dark rock down both walls, lit from inside",7,"#7d5a56","#5f4442",2,"#4a3436",.0,"none: red light on water"),
 "Vein out":("the pipes","L1","three broken clay pipes in the west wall at (49,-8) pour water",7,"#b7a08a","#9a846e",1,"#a88468",.25,"watercress"),
 "Lee":("the hound, the great wall, the tents","L1+s","long, so it has three: his hound, stone, 22 m long, asleep on the mound south-west of it (-31,46), nose to the east; the great wall in the middle; the defenders' three red and cream tents on the north-east lip (30,75)",0,"#5f8f4a","#4c7a40",0,"#8d8a72",.4,"lavender only west of x -14, sunflowers only east of x 14"),
 "Cairn":("the cairn","s","a pile of round stones 11 m tall with a fire on top, behind the start (0,86)",7,"#9aa0a3","#7f8588",2,"#6e757a",.2,"white heather"),
 "Knuckles":("the dice","s+L2","he was playing dice: the two dice are already the covers, L2 adds a third, 5 m, on the west bank (-69,55)",4,"#b08f78","#97775f",4,"#a58871",.1,"clover"),
}
# hills and hollows: x, y, half width east, half width north, metres up (+) or down (-). Smooth, never steeper than 25 degrees
HILLS=[(-20,-68,8,6,1.4),(20,-73,6.5,5,1.2),(0,-66.5,8,4,-.6),(-61,-67,8,6,1.5),(-46,-63,6,5,-.5),(-57,-55,5.5,5,.8),
 (59,-69,15,8,1.8),(70,-57,7,6,1.),(44,-55,7,5,-.6),(-8.5,-52.5,14,8.5,1.),(11.5,-52.5,14,8.5,-.9),
 (12,-38,7,5.5,1.),(-12,-35,5,6,.9),(0,-32,6,5,-.5),(0,-2,8,7,1.1),(-11,4,6,5,-.5),(13,1,5.5,6,.7),
 (-26,-35.5,8,12,-1.),(31,-34.7,8,12,1.1),(49.5,-34.7,7,12,-.7),(-58,-27,5,7,.8),(-62,-14,5,6,-.4),
 (-63,17,21,18,-1.),(-49,4,6.5,7,.8),(-71,35,7,6,1.),(-54,33,6,6,.5),(-90,-6,14,9,1.1),(-90,25,14,8,-.35),(-75,47,9,12,.8),
 (-22.5,3,6,5,-.5),(-35,18.7,6,14,.7),(-12,26,6,5,.7),(37,-1,8,6,-.4),(37,21,12,9,.8),
 (72,-13,8,8,1.3),(60.5,-42,6,6,-.6),(82,-22,4.5,5,.5),
 (50,24,7,8,1.3),(84,9,7,7,1.2),(59,10,7,6,-.7),(80,29,7,6,-.5),(96,10,14,10,1.),(67,46,9,6,.8),(82,44,6,6,-.4),
 (-31,61.5,10,7,1.2),(30,60.5,9,7,-1.),(0,57.5,9,3.8,-.6),(12,47,6,6,.8),(-8,48,7,6,-.5),(-54,49,6,6,.8)]
# how high the bank stands over the path beside it, and how wild its top is
BANKS={"Landing":(3.6,1.),"Meadow":(4.2,2.2),"Orchard":(3.8,1.4),"Wrist":(6.2,1.6),"Cuff":(3.4,.6),"Cleft":(7.6,2.),"Narrow":(6.6,.8),"Basin":(4.6,2.4),"Burrow":(6.4,1.4),"Lych":(6.0,1.2),"Trellis":(3.4,1.),"Hip":(6.8,2.4),"Shrine":(4.4,.8),"Ribs":(5.6,1.6),"Marrow":(6.2,1.),"Spine":(5.,1.4),"Blade":(4.2,1.6),"Lee":(4.4,3.),"Cairn":(3.6,1.2),"Knuckles":(5.4,1.4),"Fingertips":(3.4,1.2),"Elbow":(5.4,1.),"Nape":(6.2,2.),"Temple":(4.6,1.)}
