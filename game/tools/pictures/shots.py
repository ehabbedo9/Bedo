# Every picture of the film: name -> (who is in it, what is seen, seed). People are given by their reference face, so they stay themselves.
# The camera is always the eyes of the one who was there.
# Two were finished by hand after painting: 3f is a crop (200, 14, 1088, 514) of the painted picture, 9c was made darker with .90 * x ** 1.45.
STYLE = " Plain draped robes and mantles of first-century Judea and Galilee in smooth woven linen cloth, real skin texture with pores, natural light only, clear air, 65mm film, 40mm lens, natural colour, soft contrast, shallow depth of field, photorealistic cinematic film still."
EMPTY = {'7k', '1b', '1e', '2i', '3g', '5b', '6f', '7f', '8e', '8g', '9a', '9b', 'ab', 'f5', '8b'} # nobody there: the sentence about robes would bring people in
PLAIN = " Natural light only, clear air, 65mm film, 40mm lens, natural colour, soft contrast, shallow depth of field, photorealistic cinematic film still."
NIGHT = " Deep blue night, only firelight on the faces, dark but readable."
DUSK = " Dusk after sunset, violet-blue sky, warm light of a small fire on the face."
RIVER = " The Jordan river in early morning, green-brown water, reeds and tamarisk trees, pale limestone hills, low warm sun."
STORM = " Wooden fishing boat on the Sea of Galilee in a violent night storm, driving rain, huge dark waves, cold blue-grey light, dark background."
HILL = " Grassy hillside with wild flowers above the Sea of Galilee, late golden afternoon."
ROOM = " Upper room in Jerusalem at night, plastered stone walls, lit only by small open flames burning in shallow clay saucers of oil on the table, warm low light, deep shadows, dark background."
GARDEN = " Olive grove of Gethsemane at night under a full moon, ancient twisted trunks, blue moonlight, thin ground mist."
CROSS = " Bare rocky hill outside Jerusalem, heavy dark storm clouds, dim grey light, solemn, dignified and restrained."
LOOKS = " His face is calm and noble, mouth closed, a soft tender smile only in the eyes and the corners of the lips."
DAWN = " Garden outside Jerusalem at the first light of dawn, limestone rock, fig and almond trees, dew, wild flowers."
LAKE = " Shore of the Sea of Galilee at dawn, still water like glass, thin mist, a wooden fishing boat and nets, pebbles."
# What each of them wears, so that nothing modern slips in with the reference face.
LINEN = "a plain light undyed linen tunic with long loose sleeves, and his dark wavy hair falls to his shoulders"
WEAR = {
 'jesus': "a long undyed linen tunic with long loose sleeves and a dark red draped mantle over one shoulder, and his dark wavy hair falls to his shoulders", 'peter': "an olive-brown woven tunic with sleeves and a rough cloak", 'john': "a sand-coloured linen tunic with sleeves", 'judas': "a dark brown linen tunic and a dark cloak thrown over the shoulders",
 'andrew': "an ochre linen tunic and a grey cloth wound loosely around the head", 'elder': "a sheepskin cloak and a long cloth wound loosely around the head", 'shepherd': "a brown draped cloak and a long cloth wound loosely around the head", 'joseph': "a brown tunic, a striped draped mantle and a long cloth wound loosely around the head", 'mary': "a blue linen veil over her hair and a plain tunic",
 'mary_old': "a dark blue veil over her hair and a plain dark collarless robe", 'magdalene': "a madder-red veil", 'john_old': "a dark blue-grey shawl over his head and shoulders", 'baptist': "a rough camel-hair garment with a leather belt", 'centurion': "Roman scale armour and a dark red cloak",
}
BARE = {'8b', '2g', 'aa'} # no word about clothes here
RISEN = {'9d', '9e', '9f', 'aa', 'ac', 'ad', 'ae'} # after the resurrection: light linen only
def wear(name, who): return ''.join(f" The {'woman' if x in ('mary', 'mary_old', 'magdalene') else 'man'} from image {k + 1} wears {LINEN if x == 'jesus' and name in RISEN else WEAR[x]}." for k, x in enumerate(who) if x in WEAR and name not in BARE)
# A first attempt that was nearly right goes back in as 'draft_…' and only the mistake is described.
SHOTS = {
 # --- the old man who tells it
 'f1': (['john_old'], "The old man from image 1 sits by a small driftwood fire on a hill above the sea, medium close-up, wrapped in his dark blue-grey shawl, wrinkled hands folded on a walking stick, turned to the camera as if to a grandchild, gentle and tired, looking at us." + DUSK, 3),
 'f2': (['john_old'], "Close-up of the old man from image 1 by the fire, his eyes closed, face lifted a little, remembering, a tear on his cheek, faint smile." + DUSK, 4),
 'f3': (['john_old'], "Close-up of the old man from image 1 deep in the night, the fire has burned low to red embers, stars in the sky behind him, he looks at the camera and speaks quietly." + NIGHT, 5),
 'f4': (['john_old'], "The old man from image 1 sits on the hill above the sea at the very first light of morning, the fire is only ash and a thread of smoke, pale pink horizon behind him, he looks at the camera with wet shining eyes and great peace, holding out a small lit clay oil lamp towards us in both hands.", 6),
 'f5': ([], "Still life at sunrise, an empty landscape without any people: on a flat stone on a grassy hill above the sea lies a neatly folded dark blue-grey cloth, and beside it a small round clay oil lamp burning with a tiny flame, a little grey ash and burned wood in front of the stone, golden light on the grass, the wide calm sea behind.", 307),
 # --- 1 the night of the shepherds, seen by the youngest of them
 '1a': (['elder','shepherd'], "The old shepherd from image 1 sits on the left and the shepherd from image 2 sits on the right of a small campfire in an open field, both wrapped in heavy cloaks and sheepskins, warming their hands, sheep lying in the dark behind them, low hills and a sky full of stars." + NIGHT, 11),
 '1b': ([], "A flock of sheep lying and standing in a dark field at night, moonlight along their wool, one lamb looking at the camera, stars above low Judean hills." + NIGHT, 12),
 '1c': (['elder','shepherd'], "The old shepherd from image 1 and the shepherd from image 2 asleep on both sides of a dying campfire, only red embers, heads bowed under their cloaks, sheep in the dark, a sky full of stars, one star much brighter low over the hills." + NIGHT, 13),
 '1d': (['elder', 'shepherd'], "An open field near Bethlehem in the middle of the night, a deep blue sky with stars; the whole field is lit by a soft even golden glow that falls from high above, outside the picture, as if the night itself had become warm. In the foreground, seen from the side, the old shepherd from image 1 and the shepherd from image 2 have fallen to their knees, faces lifted, amazed, golden light on their faces, sheep lifting their heads, dark hills on the horizon.", 14),
 '1e': ([], "An empty night landscape without any people: looking up into a vast deep blue night sky over low dark hills, thousands upon thousands of tiny warm golden lights like floating sparks rising in a wide river from the horizon to the zenith between soft clouds, immense, silent, majestic.", 15),
 '1f': (['shepherd'], "Close-up of the shepherd from image 1 by the fire at night, breathless, eyes wide and wet with joy, speaking to us." + NIGHT, 16),
 '1g': (['mary', 'joseph', 'plate/1j'], "Inside a small limestone cave stable at night. In the middle stands the stone feeding trough from image 3 filled with straw, and in it lies the one newborn baby from image 3, wrapped in white linen, asleep. The young woman from image 1 kneels behind the trough and looks down at the baby, the man from image 2 stands beside her leaning on a wooden staff, an ox in the shadow behind them, straw on the floor, warm low firelight from the left, deep shadows, intimate, painterly.", 117),
 '1h': (['mary'], "Close-up of the young woman from image 1 in a dim cave stable at night, warm light of an oil lamp from below left, looking down with infinite tenderness, faint exhausted smile, straw behind her.", 18),
 '1i': (['joseph'], "Close-up of the man from image 1 in a dim cave stable at night, tired, eyes wet, leaning on a wooden staff, looking down with wonder, warm firelight on one side of his face, plain dark rock behind him.", 19),
 '1j': (['mary'], "Close view into a rough stone feeding trough filled with straw: a real newborn baby wrapped in white linen bands asleep, tiny hand holding one finger of the young woman from image 1, who bends over it alone, her face soft in the background, warm firelight from the left, plain dark cave wall behind.", 20),
 '1k': (['mary'], "The young woman from image 1 sits in the straw of the cave stable holding her sleeping newborn wrapped in white linen against her chest, she looks up into the camera with a quiet grateful smile, warm firelight from the left on her face, plain dark rock wall behind her, deep shadows.", 21),
 # --- 2 the river, seen by someone in the crowd
 '2a': (['baptist'], "The man from image 1 stands waist-deep in the river in the middle distance, arms raised, calling out, men with beards and women in veils, all in long robes, standing on both banks among the reeds listening." + RIVER, 31),
 '2b': (['baptist'], "Medium close-up of the man from image 1 standing waist-deep in the river, wet, calling out with great force." + RIVER, 32),
 '2c': (['baptist'], "Medium close-up of the man from image 1 standing alone waist-deep in the river, suddenly silent, lips parted, staring past the camera into the distance, overwhelmed, only water and reeds around him." + RIVER, 33),
 '2d': (['jesus'], "The man from image 1 comes walking down a path through tall reeds to the river bank, alone, calm, low morning sun behind him, a few bearded men in head cloths and women in veils among the reeds turning to look at him." + RIVER, 34),
 '2e': (['baptist', 'jesus'], "The man from image 1 on the left and the man from image 2 on the right stand waist-deep in the river facing each other, close, seen from the side, the man from image 1 bows his head, humble and shaken, the man from image 2 looks at him calmly and seriously." + RIVER, 135),
 '2f': (['jesus'], "Close-up of the man from image 1 standing in the river, speaking gently, water light moving on his face, linen tunic wet." + RIVER, 36),
 '2g': (['jesus'], "Extreme close-up from directly above: only the face of the man from image 1 lying at the surface of clear green river water, eyes closed, the water already covering his ears and cheeks, his long dark hair spread around him in the water, small rings of light on the surface, one weathered brown hand laid gently on the crown of his head, complete peace." + RIVER, 238),
 '2h': (['jesus'], "Close-up of the man from image 1 rising out of the river, eyes closed, face lifted to the sky, soaked hair and beard, drops of water caught in the morning sun." + RIVER, 38),
 '2i': ([], "Looking up at a morning sky over the river valley, the clouds parting softly, deep blue between warm lit clouds, a single white dove with open wings gliding down towards the camera.", 39),
 '2j': (['jesus'], "Close-up of the man from image 1, soaked hair and wet linen tunic, on the river bank, he has stopped in front of us and looks straight into the camera as if he knows our name, very gentle." + RIVER, 40),
 # --- 3 the storm, seen from the boat
 '3a': (['peter'], "The man from image 1 soaked, hauling on a rope with all his strength, shouting over the wind, a wall of water behind him." + STORM, 41),
 '3b': (['andrew'], "The man from image 1 soaked, bailing water out of the flooded boat with a wooden bucket, a wave breaking over the side." + STORM, 42),
 '3c': (['jesus'], "In the stern of the boat the man from image 1 lies fast asleep on a coarse cushion under his dark red mantle, face completely peaceful, a faint warm light on his face, rain, dark waves behind." + STORM, 43),
 '3d': (['jesus'], "The man from image 1 stands in the stern of the boat, hair and mantle whipped by the wind, one hand stretched out over the sea, looking at the waves with calm authority." + STORM, 44),
 '3e': (['jesus'], "The man from image 1 stands in the same wooden boat, wet hair, looking at us with a quiet question in his eyes. The sea around is perfectly flat like a mirror, the storm clouds have opened, last golden light of sunset on the horizon.", 45),
 '3f': (['peter', 'andrew'], "Close two-shot of exactly two men, heads and shoulders filling the picture: the man from image 1 on the left and the man from image 2 on the right, soaked, side by side, lifting wide astonished eyes a little above the camera, behind them only the flat calm sea like a mirror in the golden light of sunset.", 147),
 '3g': ([], "The Sea of Galilee perfectly still after a storm, a mirror of golden and violet clouds to the horizon, seen from the bow of a small wooden fishing boat, a wet rope on the wood.", 47),
 # --- 4 the hill
 '4a': (['jesus'], "The man from image 1 sits on a low rock on the hillside teaching with open hands. In the grass around him sit thirty people in long robes, veils and head cloths. On the left a very old man with a wooden staff and beside him a woman in a black veil; right in front of the rock, at his feet, a small boy of six with dark curls in a brown tunic, looking up at him; on the right two bearded brothers in head cloths stand apart from each other with folded arms. The lake far below." + HILL, 151),
 '4b': (['jesus'], "Medium close-up of the man from image 1 sitting on a rock on the hillside, speaking with open hands, kind and serious." + HILL, 52),
 '4c': ([], "Close-up portrait of a very poor old Galilean man sitting in the grass in a patched single garment, both hands on a rough staff, deeply lined face, listening with hope in his eyes." + HILL, 53),
 '4d': ([], "Close-up portrait of a Galilean widow of forty in a black veil sitting in the grass, silent tears on her cheeks, looking up as if someone had just said her name." + HILL, 54),
 '4e': ([], "A small Galilean boy of six with dark curls in a simple brown tunic sits cross-legged in the grass in the front row, chin on his fists, big brown eyes, half smile." + HILL, 55),
 '4f': ([], "Two adult Galilean brothers with long dark hair under head cloths, dark beards and long robes standing back to back in the grass, arms folded, faces hard, each refusing to look at the other." + HILL, 56),
 '4g': ([], "Two adult Galilean brothers with long dark hair under head cloths, dark beards and long robes embracing each other, one with his eyes shut and crying." + HILL, 57),
 '4h': (['jesus'], "The man from image 1 sits on a rock and laughs from the heart together with a small boy of six with dark curls who stands beside him and shows him a wild flower." + HILL, 58),
 '4i': (['jesus'], "The man from image 1 stands on the hillside at sunset looking straight at us, medium close-up, deep orange sky, wind in his hair, men in head cloths and women in veils sitting in the grass behind him softly out of focus.", 59),
 # --- 5 the blind man of Jericho
 '5a': (['jesus'], "Close-up from slightly below, as if we were kneeling in the dust: only the man from image 1, his face bends down towards us and fills the picture, deep blue sky behind him, moist shining eyes looking straight into ours with great tenderness and compassion, calm serious mouth with the faintest beginning of a smile, dry hair moved by the wind, warm sunlight on his cheek.", 161),
 '5b': ([], "Looking straight up into an enormous deep blue sky with a few white birds flying, the top of a palm tree at the edge, dazzling and wide.", 62),
 '5c': ([], "A laughing Judean boy of eight with long tousled dark curls and a missing front tooth, in a rough brown tunic on a dusty road, men in head cloths and women in veils behind him softly out of focus, palm trees of Jericho, bright midday sun.", 163),
 '5d': (['jesus'], "Seen from behind: the man from image 1 walks away along a dusty road between palm trees and golden grass, dark red mantle over his linen tunic, a small crowd of men in head cloths and women in veils walking with him, long afternoon light, he has turned his head back over his shoulder to look at us.", 64),
 # --- 6 the upper room, seen by Peter
 '6a': (['jesus'], "We look down from our seat at the man from image 1, the only person in the picture: he kneels on the stone floor right in front of the camera, a white linen towel tied around his waist, both hands in a wide clay basin of water, he lifts his face and looks up into the camera with humble love." + ROOM, 171),
 '6b': (['jesus','john'], "A long low wooden table with bread, clay bowls and cups; in the middle sits the man from image 1, next to him the young man from image 2, along both sides of the table ten other Judean men with long dark hair and full beards in long robes and head cloths, all turned towards him, flat round breads." + ROOM, 72),
 '6c': (['jesus'], "Close-up of the man from image 1 at the table in lamplight, deep sorrow in his eyes, speaking quietly." + ROOM, 73),
 '6d': (['john'], "Close-up of the young man from image 1 at the table, shocked, hand on his chest, asking." + ROOM, 74),
 '6e': (['judas'], "Close-up of the man from image 1 at the table, staring down at his clay bowl, jaw tight, not looking at anyone, half his face in shadow." + ROOM, 75),
 '6f': ([], "Close on the end of a low rough wooden table at night: a clay bowl with a torn piece of flat bread left in it and one small flame in a clay saucer, a cushion pushed aside on the stone floor, behind it an open dark doorway in a solid stone wall and black night outside, nobody there, deep shadows in all the corners." + ROOM, 178),
 '6g': (['jesus'], "Frontal medium close-up of the man from image 1 behind the table: he holds one thin round flat unleavened bread upright before his chest, his left hand on its left edge and his right hand on its right edge, eyes raised to heaven in prayer." + ROOM, 179),
 '6h': (['jesus'], "The man from image 1 leans across the table and holds out a piece of broken flat bread to us, his hand near the camera, looking into our eyes." + ROOM, 78),
 '6i': (['jesus'], "The man from image 1 at the table holds a simple clay cup in both hands before his chest, looking at us, solemn and loving." + ROOM, 79),
 '6j': (['jesus'], "Close-up of the man from image 1 in lamplight, a tear on his cheek, smiling a little, looking at us as one looks at friends for the last time." + ROOM, 80),
 # --- 7 the garden and the courtyard, seen by Peter
 '7a': (['jesus'], "The man from image 1 kneels alone at a large flat rock some steps away, seen from the side, hands clasped on the stone, head bowed." + GARDEN, 81),
 '7b': (['jesus'], "Seen from the ground as if we had just woken: the man from image 1 stands over us and looks down, pale moonlit face wet with sweat, deep sorrow, no anger." + GARDEN, 82),
 '7c': (['jesus'], "Close-up of the man from image 1 kneeling at the rock, moonlight on his face lifted to the sky, tears, lips parted in prayer." + GARDEN, 83),
 '7d': ([], "Burning torches coming between the black olive trunks at night, dark figures of bearded temple guards in head cloths and long robes with clubs and flaming wooden torches, smoke, menace, seen from the ground.", 84),
 '7e': (['judas'], "Close-up, the face of the man from image 1 fills the picture under the edge of his dark cloak drawn over his head, warm light of a torch on one half of his clean unhurt face and blue night on the other half, troubled guilty eyes looking past the camera, dark olive leaves out of focus behind him.", 186),
 '7f': ([], "The large flat rock among the olive trees in moonlight, nobody there, a dark red mantle left lying on the ground." + GARDEN, 86),
 '7g': ([], "Night courtyard of a stone house in Jerusalem, a charcoal fire in an iron brazier in the middle, servants and guards in long robes and head cloths standing around it warming their hands, one young servant woman turning to look straight at us with suspicion, orange firelight, cold blue darkness beyond the arches.", 87),
 '7h': ([], "Close-up of a young Judean servant woman in firelight at night pointing at us, narrowed eyes, speaking, stone arches in the dark behind her.", 88),
 '7i': ([], "Close-up of a stern temple guard of forty with a long black beard and a dark cloth wound around his head, in firelight at night, leaning towards us, certain he knows us, rough dark stone wall behind him.", 189),
 '7j': (['jesus'], "Across a dark stone courtyard between two bearded guards in head cloths the man from image 1, hands bound in front of him, has turned his head and looks straight at us over his shoulder, firelight on his face, no reproach, only love and sorrow. First grey light of dawn above the wall.", 90),
 '7k': ([], "The empty stone courtyard of an ancient house with round arches at the first grey light of dawn: in the middle of the worn paving stones a low dark fire bowl on legs with dying red embers and one thin thread of smoke, a rooster standing on a low stone wall against the pale sky, nobody there, lonely and still, deep blue shadows.", 194),
 # --- 8 the cross, seen by John
 '8a': (['plate/8g'], "Seen from far below on a bare rocky slope: the three wooden crosses from image 1, small dark silhouettes side by side on the hilltop against a huge stormy sky, a few people in long robes and veils standing close together at their foot." + CROSS, 201),
 '8b': (['draft_8b'], "The same picture as image 1, the same man in front of the same wooden cross in the same rain, but now his shoulders are bare and his face shows deep sorrow and exhaustion: eyebrows drawn up in compassion, lips slightly parted, his open eyes full of tears look straight into ours and forgive. Clean unhurt skin.", 208),
 '8c': (['mary_old'], "Close-up of the woman from image 1 standing in the wind, her face lifted, silent tears running down her cheeks, one hand holding the edge of her veil at her throat." + CROSS, 203),
 '8d': (['mary_old'], "Close-up of the woman from image 1 turned to the camera, eyes full of tears and tenderness, she holds out her open hand towards us in the foreground, asking for ours." + CROSS, 204),
 '8e': (['draft_8e'], "The same picture as image 1, the same dark hill and black clouds, but the three crosses are bare and empty: no cloth, no ladder, only sky between them.", 209),
 '8f': (['centurion'], "Close-up of the man from image 1 standing in the wind and rain, helmet under his arm, looking up, shaken, eyes wet." + CROSS, 106),
 '8g': ([], "Three empty wooden crosses on the hill at dusk after the storm, a ladder leaning on the middle one, a long white linen cloth moving in the wind, violet sky, nobody there.", 107),
 '8h': (['mary_old'], "The woman from image 1 sits at the foot of a rock at dusk holding a piece of folded linen against her cheek, eyes closed, as she once held a child, violet light.", 108),
 # --- 9 the garden tomb, seen by Mary Magdalene
 '9a': ([], "A tomb cut in a limestone rock face before sunrise, the great round stone rolled aside, the low doorway open and black, wild flowers and grass, blue half-light, nobody there." + DAWN, 111),
 '9b': ([], "Inside a dim cave cut in the rock, a rough stone ledge along a solid rock wall, white linen cloths lying loosely folded on it and one small cloth rolled up by itself, very soft early light from the left on the linen, deep quiet shadows, nobody there.", 212),
 '9c': (['draft_9c'], "The same picture as image 1, but both young men are clean-shaven and beardless, their white robes reach the ground, and a soft golden glow comes from them and lights the stone around them.", 215),
 '9d': (['jesus'], "A man stands in a garden some steps away against the rising sun, seen as if through tears, his face in shadow and out of focus, plain light linen clothes, almond trees." + DAWN, 114),
 '9e': (['jesus'], "Close-up of the man from image 1 in plain light linen, alive, first golden sun on his face, looking at us as one looks at a friend who has been crying, eyes shining with love." + LOOKS + DAWN, 215),
 '9f': (['jesus'], "The man from image 1 stands in the garden among wild flowers in golden sunrise light, both open hands held low and a little towards us, still and majestic, looking at us." + LOOKS + DAWN, 216),
 # --- 10 the shore, seen by Peter
 'aa': (['jesus', 'john'], "The man from image 1 kneels by a small charcoal fire on the shore in a long light undyed robe and mantle down to the ground, holding out flat bread, his face lifted and looking at us; behind the fire sit the young man from image 2 and an old fisherman, wrapped in rough cloaks and head cloths, fish on the glowing embers." + LAKE, 122),
 'ab': ([], "Close view of a small charcoal fire between stones on a pebble beach at dawn, three fish and round flat bread on the embers, thin smoke, the still lake behind." + LAKE, 122),
 'ac': (['jesus'], "Close-up of the man from image 1 in light linen sitting on the shore facing us, elbows on his knees, asking something very quietly, his eyes searching ours." + LAKE, 123),
 'ad': (['jesus'], "Close-up of the man from image 1 on the shore, first sunlight on his face, looking at us with deep joy and forgiveness, his hand reaching out to our shoulder at the edge of the picture." + LOOKS + LAKE, 224),
 'ae': (['jesus'], "The man from image 1 stands on the shore, golden sunrise over the lake behind him, hair moving in the wind, open hands held low, looking at us with love." + LOOKS + LAKE, 225),
 # --- the first screen
 't': (['draft_t'], "The same picture as image 1, the same man walking away in the same clothes, but the golden grass has grown tall around him, up to his knees, and hides the path and his feet.", 133),
}
