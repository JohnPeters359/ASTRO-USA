"""P07 recipes. All weights are raw edible grams per person, including dry equivalents.
Water and optional flavorings are for the full six people. All field methods are trial recipes."""
meals=[]
def add(name,grams,water,mins,power,gear,flavor,cue,*steps):
    assert len(grams)==7 and len(steps)>=4
    meals.append(dict(name=name,g=grams,water=water,mins=mins,kwh=power,gear=gear,flavor=flavor,cue=cue,steps=steps))
# Day 1 • F, S, potato, turnip greens, tomato, peanuts, rice
add('Skillet potato flatbreads',[65,0,170,30,0,28,40],480,50,1.55,'Grater, two skillets, rice pot','2 g ground cumin','A crisp potato fringe forms where the shreds escape the batter.',
'Start the rice using the covered-pot method. Coarsely grate the potatoes into a clean towel, squeeze out the liquid and loosen the shreds.',
'Finely cut the leaves. Whisk the flour with 420 mL of the extra water. Fold in potatoes, greens and optional cumin. Add the last 60 mL if the mix is stiff.',
'Heat two nonstick pans over medium heat. Divide into twelve flatbreads. Spread each thinly, cover for 4 minutes, then flip and cook uncovered for 4–6 minutes. The centers must be fully set and the potato tender.',
'Crush the peanuts coarsely. Serve two breads with a scoop of rice and finish with the nuts. Keep the edges uncovered so they stay crisp.')
add('Tomato rice with crushed soybeans',[0,52,80,110,100,20,116],300,40,1.15,'Wide lidded pot, rice pot','4 g smoked paprika','Let the tomatoes catch lightly on the bottom before loosening the pan.',
'Cook the rice separately. Cut potatoes into 1 cm dice, chop the tomatoes and separate the sliced leaf stems from the ribbons.',
'Cook tomatoes in the wide pot for 6–8 minutes until jammy. Add the optional paprika, extra water, potatoes and stems. Cover and simmer 12–15 minutes until soft.',
'Mash half the cooked beans into the tomato juices. Add the remaining beans and greens in handfuls. Cover until the leaves wilt and the beans are hot throughout.',
'Fold the hot rice through once so tomato pockets remain. Divide the pot six ways and finish each bowl with chopped peanuts.')
add('Peanut stew with pinched noodles',[15,50,260,143,50,21,116],2400,55,1.8,'Large stockpot, rice pot, bowl','3 g ginger and 1 g chili flakes','Little torn noodles thicken the broth without a separate flour slurry.',
'Start the rice. Knead flour with 50 mL of the extra water for 3 minutes. Cover the dough and rest it for 15 minutes.',
'Cut potatoes into 2 cm chunks. Bring the remaining water to a boil with the potatoes and sliced stems. Simmer 12 minutes. Add chopped tomatoes and the optional spices.',
'Flatten the dough very thinly. Tear into thumbnail pieces, dropping them into bubbling broth one at a time. Simmer 8–10 minutes, stirring. Cut one open to check that the center is cooked.',
'Stir in the cooked beans, ribboned greens and peanuts ground to paste. Bring the stew back to a boil, stirring, until the beans are heated through. Serve over six bowls of rice.')
add('Warm peanut rice bites',[0,0,0,0,0,40,40],60,35,.48,'Rice pot, fork, shallow tray','1 g cinnamon','A soft center needs a finer grind than the outer coating.',
'Cook a fresh small batch of rice. Crush one third of the peanuts to coarse crumbs and spread them on a tray.',
'Grind the rest to paste and stir in the optional cinnamon. Add the extra warm water a spoonful at a time to soften it.',
'Mash the hot rice lightly. Work in the paste with a fork until a spoonful holds together. Use two spoons to form eighteen bites.',
'Roll in the peanut crumbs. Serve three per person while warm. Keep on a plate or in a lidded cup to catch loose crumbs.')
# Day 2
add('Peanut breakfast rice with toasted crumbs',[0,0,0,0,0,44,120],1100,38,.75,'Rice pot, saucepan, grinder','2 g cinnamon or cardamom','Grind most of the nuts smooth and leave the rest rough.',
'Cook the rice by the covered-pot method. Save one quarter of the roasted peanuts for the topping.',
'Grind the rest into a paste. Warm the extra water in a saucepan, then whisk it into the paste gradually until it looks like cream.',
'Combine the rice, peanut cream and optional spice. Simmer gently for 5–7 minutes, stirring along the bottom until the grains soften and the spoon leaves a trail.',
'Roughly crush the reserved peanuts. Ladle into six bowls and scatter the crumbs across the tops just before serving.')
add('Folded breads with green potato filling',[80,45,180,123,50,0,65],900,65,2.05,'Rolling pin, steamer, rice pot, two skillets','3 g ground coriander','Use the starchy potato to hold the filling in the fold.',
'Knead the flour with 300 mL of the water for 5 minutes. Cover and rest 20 minutes. Divide into twelve balls and roll each to a thin 18 cm round.',
'Cook the rice for a side dish. Use 500 mL in the steamer. Steam 2 cm potato pieces 14–18 minutes until tender. Mash coarsely with the cooked beans.',
'Cook finely sliced greens and diced tomatoes with the last 100 mL and optional coriander. Fold in the mash and heat through. Keep covered and hot.',
'Cook the breads in dry hot skillets for 1–2 minutes per side until speckled, set and cooked through. Wrap in a clean towel, fill and fold. Serve two per person with the rice alongside.')
add('Smashed potatoes with tomato broth',[0,57,230,160,100,25,127],1500,55,1.9,'Large pot and a 5 L rice pot','2 g turmeric and 3 g cumin','Crush some potatoes against the pot wall for body. Keep the rest whole.',
'Cook the rice, splitting the dry grains and rice water evenly between pots if needed. Slice greens thinly and chop the stems.',
'Put the extra water, stems and 2 cm potato cubes into a large pot. Simmer, covered, for 15–18 minutes. Crush one third of the cubes.',
'Add diced tomatoes, cooked beans and optional spices. Simmer for 8 minutes. Fold in the greens gradually. Cook until tender and hot throughout.',
'Blend the peanuts with a ladle of broth and stir the mixture back in off the heat. Serve the rice in wide bowls with the stew around the edges.')
add('Potato coins with thick peanut dip',[0,0,100,0,0,40,0],600,25,.55,'Steamer, small blender','1 g chili powder','Steam the coins just until tender so they hold up to dipping.',
'Cut the potatoes crosswise into 1 cm coins of similar thickness. Place over 500 mL of simmering water.',
'Cover and steam for 10–14 minutes. A knife should pass through without breaking the coin. Lift onto a clean tray.',
'Blend the peanuts to a smooth paste. Add optional chili and beat in up to 100 mL warm water, stopping when the dip holds a ridge.',
'Give each crew member an equal share of coins and a small covered cup of dip. Serve promptly.')
# Day 3
add('Tomato hash with a rice crust',[0,30,200,60,75,20,80],250,48,1.45,'Two wide skillets, rice pot','3 g sweet paprika','The crust forms when the rice stays still against the hot pan.',
'Cook the rice. Cut the potatoes into small dice and divide them between two pans with the water. Cover and steam for 10–14 minutes.',
'When tender, add the diced tomatoes, cooked soybeans and optional paprika. Cook uncovered until the tomatoes coat the potatoes.',
'Fold in sliced greens and heat through. Transfer the hash to a covered hot bowl. Press a thin layer of rice across each nonstick pan.',
'Cook undisturbed for 4–6 minutes over medium heat until golden underneath. Lift out in wedges, spoon over the hash and sprinkle with chopped nuts.')
add('Hand-cut noodles in tomato and greens',[55,32,100,120,75,28,70],2550,55,1.6,'Rolling pin, stockpot, rice pot','4 g garlic powder','The broth cooks the noodles directly and keeps their starch in the meal.',
'Knead flour with 180 mL water for 4 minutes. Rest covered for 15 minutes. Roll into three thin sheets and cut into narrow ribbons. Start the rice.',
'Bring the remaining extra water to a boil. Add thin potato slices and finely cut stems. Simmer 10 minutes, then add chopped tomatoes and optional garlic.',
'Separate the ribbons as they go into the simmering pot. Cook 5–8 minutes, stirring until there is no raw center. Add cooked beans and shredded greens and return to a boil.',
'Crush the peanuts. Spoon rice into six bowls, add broth and noodles, and scatter peanuts over each bowl. Serve immediately before the noodles absorb the liquid.')
add('Stuffed potatoes with peanut greens',[0,40,210,103,0,26,162],350,65,2.3,'Oven, baking sheet, rice pot, skillet','2 g dried thyme','A fluffy, rough potato surface holds more sauce.',
'Heat the oven to 210 °C. Scrub and pierce the potatoes, leaving them unwrapped. Bake 45–60 minutes or until completely tender. Start the rice halfway through.',
'Finely chop the greens. Cook the stems in half the water for 4 minutes, add the leaves and cooked beans, and heat covered until tender and hot.',
'Grind the nuts and whisk with the remaining hot water and optional thyme. Stir half into the pan. Split the potatoes and fluff their centers with a fork.',
'Divide the rice and potatoes among six plates. Spoon the beans and greens over the potato centers and finish with the reserved sauce.')
add('Thin peanut wafers',[25,0,0,0,0,35,0],115,30,.85,'Rolling pin, oven, lined tray','1 g ground ginger','An even thickness matters more than a perfect shape.',
'Heat the oven to 180 °C. Grind half the peanuts into paste and chop the rest very finely.',
'Mix flour, optional ginger and ground peanuts. Work in the water slowly until a pliable dough forms. Press in the chopped peanuts.',
'Roll between parchment sheets to 2 mm. Remove the top sheet. Score into twenty-four pieces and prick with a fork.',
'Bake 15–20 minutes until dry and golden through the middle. Break along the scores when cool. Serve four each with a crumb-catching tray.')
# Day 4
add('Green griddle cakes with peanut cream',[50,22,100,83,0,29,40],950,45,1.35,'Rice pot, two griddles, fine grater','2 g black pepper','A fine grate helps the potato cook as fast as the batter.',
'Cook the rice. Mash the cooked beans with 200 mL of the extra water. Finely grate the potatoes and slice the greens very thinly.',
'Whisk the flour and 500 mL water into the beans. Fold in the grated potatoes, greens and optional pepper. Thin the batter with a spoonful of the remaining water if needed.',
'Spread eighteen thin cakes across two medium-hot griddles in batches. Cook 4–5 minutes per side until tender throughout with no wet batter. Heat the centers to at least 74 °C.',
'Blend the peanuts with the remaining warm water. Serve three cakes per person over hot rice with the peanut cream alongside.')
add('Blistered tomato rice bowls',[0,40,140,90,150,20,130],450,40,1.4,'Rice pot, wide skillet, steamer','3 g crushed fennel seed','Blackened spots on the tomato skins add a smoky note.',
'Cook the rice. Steam 1 cm potato cubes over the extra water for 12–15 minutes until tender, adding sliced greens for the last 4 minutes.',
'Halve the tomatoes and lay them cut side down in a hot dry skillet. Leave them for 3 minutes. Turn and let the skins blister in patches.',
'Roughly crush half the tomatoes with the optional fennel. Add the cooked soybeans and heat through. Coat the potatoes and greens with this sauce.',
'Layer rice, vegetables and the reserved tomato halves. Split the roasted peanuts with the flat of a spoon and press them into the sauce.')
add('Potato dumplings in green broth',[30,40,270,110,0,20,102],2600,60,1.8,'Steamer, stockpot, rice pot, masher','3 g dried dill','Press the potatoes while hot and let steam escape before adding flour.',
'Steam the diced potatoes over 600 mL water until tender, 15–20 minutes. Mash and let the surface dry for 5 minutes. Start the rice.',
'Mix the mash lightly with all the flour. Shape into thirty-six small flattened dumplings with damp spoons. Test one in simmering water. If it breaks up, cook the rest as small spoonfuls to thicken the soup.',
'Use the remaining 2 L for the broth. Simmer sliced stems, cooked beans and optional dill for 6 minutes. Add dumplings in batches for 6–8 minutes until set and fully cooked inside.',
'Add thin leaves and ground peanuts. Heat through, stirring around the dumplings. Divide the rice and broth into six bowls with six dumplings each if intact.')
add('Pressed rice squares with peanut filling',[0,0,0,0,0,40,40],50,36,.52,'Rice pot, small square pan, parchment','1 g ground cinnamon','A thin filling stays put when the rice is pressed.',
'Cook the rice fresh. Mash one third of the hot rice, then mix it back into the loose grains.',
'Grind the peanuts until creamy. Beat in optional cinnamon and enough hot water from the allowance to make a spread.',
'Line a small square pan. Press in half the warm rice. Spread with peanut paste, top with remaining rice and press gently through a second clean sheet.',
'Lift out immediately. Cut with a damp knife into twelve squares and serve two each. Skip room-temperature storage.')
# Day 5
add('Golden potato and rice porridge',[0,0,120,0,0,35,120],1700,45,1.05,'Large rice pot, coarse grater','2 g turmeric and 1 g ginger','Grated potato melts into the rice for a silky texture.',
'Rinse the rice in a sieve if needed. Put it in a large pot with its measured rice water and the extra water together. Bring to a boil.',
'Coarsely grate the potatoes into the pot. Add optional spices. Lower the heat and cook partly covered for 25–30 minutes, stirring frequently along the base.',
'Mash a few grains against the pot. If they still have a hard core, add a little potable water and keep cooking. The potato should disappear into the porridge.',
'Swirl in half of the finely ground peanuts. Let the porridge stand for 3 minutes, ladle it into six bowls and top with the remaining nuts.')
add('Greens parcels with tomato glaze',[0,52,100,170,110,24,95],650,50,1.45,'Rice pot, covered sauté pan, tongs','2 g dried oregano','Overlap small leaves to make larger wrappers. Save the stems for the glaze.',
'Cook the rice. Choose twelve broad leaves and trim the thick ribs. Soften in steam over 350 mL water for 2–3 minutes. Lay the leaves flat.',
'Dice the potatoes finely. Simmer with the remaining 300 mL and chopped stems for 12 minutes. Add the chopped spare leaves and cooked soybeans. Heat through and mash lightly.',
'Mix a third of the rice and the ground nuts into the filling. Spoon a small amount onto each leaf. Fold in the sides and roll up. Keep surplus filling for the plates.',
'Crush the tomatoes with optional oregano in the pan. Nestle rolls seam down and cover for 8–10 minutes, until the centers reach 74 °C. Serve two each with the remaining rice, filling and glaze.')
add('Skillet pie with a soft soy center',[55,50,290,113,40,0,97],900,60,1.85,'Steamer, two oven-safe pans, rice pot','3 g garlic powder and 1 g pepper','Give the potato lid ridges with a fork so the edges brown.',
'Heat the oven to 210 °C. Steam potato cubes over 500 mL water for 15–18 minutes and mash until smooth. Start the rice separately.',
'Divide chopped tomato, cooked beans, sliced stems and 250 mL water between two pans. Cook 6 minutes. Add shredded greens and the optional spices. Heat to a vigorous simmer.',
'Work the flour and up to 150 mL water into the mash. Spread thinly across both pans, leaving a gap at the edge so steam can escape. Score with a fork.',
'Bake 20–25 minutes until the top is set and the flour has cooked through. Check the center reaches 74 °C. Rest 5 minutes. Divide each pie in thirds and serve with rice.')
add('Peanut pinwheels',[25,0,0,0,0,50,0],180,28,.52,'Rolling pin, nonstick skillet, grinder','1 g cinnamon','Keep the filling away from the edge so it stays inside each spiral.',
'Mix the flour with 95 mL of the water. Knead briefly, cover and rest 10 minutes. Divide into six equal pieces.',
'Grind the peanuts, add optional cinnamon and beat in the remaining hot water a little at a time to form a thick paste.',
'Roll each dough piece into a very thin circle. Cook in the dry pan 1–2 minutes per side until spotted and fully cooked. Stack under a clean towel.',
'Spread one sixth of the paste on each warm bread and roll tightly. Cut each into three pinwheels. Serve one roll per person.')
# Day 6
add('Tomato pancakes with warm soy spread',[80,32,0,40,75,25,0],990,42,1.24,'Two skillets, bowl, small saucepan','2 g smoked paprika','The juices from diced tomato help thin the batter.',
'Cut the tomatoes into fine dice. Whisk the flour with 700 mL water. Fold in tomatoes, finely cut greens and optional paprika. Rest for 5 minutes.',
'Grind the peanuts coarsely. Mash the cooked soybeans with the remaining water in a saucepan. Heat while stirring until the spread reaches 74 °C.',
'Use two dry nonstick skillets over medium heat. Make eighteen thin pancakes in batches. Cook 3–4 minutes on each side until set with no raw flour center.',
'Serve three pancakes per person. Spread the warm mash over each, sprinkle with ground peanuts and fold in half.')
add('Crisp rice and potato stacks',[0,35,220,110,0,24,130],750,55,1.9,'Two wide skillets, steamer, rice pot','3 g curry powder','Press one broad cake per pan and cut wedges instead of turning individual patties.',
'Cook the rice. Steam the cubed potatoes above 500 mL water for 15 minutes or until very soft. Mash while hot.',
'Mix half the rice with the mash and optional spice. Press into two dry nonstick pans in thin, even layers. Cook over medium heat for 7–9 minutes until golden on the bottom.',
'In a separate pot simmer chopped greens and cooked soybeans with the remaining water for 6–8 minutes. Check the beans are hot throughout and fold in the remaining rice.',
'Cut each cake into six wedges. Serve two per person over the soy and rice mixture. Spoon coarsely crushed roasted peanuts over the wedges.')
add('Tomato peanut braise over rice',[0,35,240,133,75,25,142],1200,45,1.58,'Wide pot, rice pot, whisk','2 g cumin and 2 g dried chili','Whisk hot liquid into the nut paste away from the burner to avoid scorching.',
'Start the rice. Cut potatoes into 2 cm pieces and slice stems finely. Simmer in the extra water until the potato edges soften, about 14 minutes.',
'Add chopped tomatoes and the optional spices. Cover and simmer for another 6 minutes. Grind the peanuts to paste in a separate bowl.',
'Whisk one ladle of hot tomato broth into the paste. Stir the loosened paste back into the pot with cooked beans and sliced greens.',
'Cook gently for 5–8 minutes, stirring the base, until the greens are tender and the beans are heated through. Spoon over hot rice and serve immediately.')
add('Potato and peanut rice rounds',[0,0,50,0,0,35,40],450,40,.88,'Steamer, rice pot, skillet','2 g toasted ground cumin','A light press in the pan makes a thin crust around a soft middle.',
'Start a small batch of fresh rice. Steam the potatoes over the extra water in 1 cm pieces for 10–12 minutes until very tender.',
'Mash potato and rice together. Grind the roasted peanuts and mix them into the mash with the optional cumin.',
'Divide into eighteen balls with two spoons. Flatten to 1 cm thickness, keeping the edges smooth to reduce cracking.',
'Brown in a dry nonstick skillet for 3–4 minutes per side. Serve three rounds per person directly from the pan.')
# Day 7
add('Rice rolls with green soybean mash',[0,36,130,80,0,20,86],700,48,1.36,'Rice pot, steamer, covered skillet','2 g garlic powder','A damp spoon helps you spread the warm rice without crushing the wrapper.',
'Cook the rice and mash a quarter of the grains into the rest. Select twelve large leaves, trim the ribs and steam over 500 mL water for 2 minutes until flexible.',
'Steam the diced potatoes over the remaining steaming liquid until tender. Keep the pot from running dry. Finely chop spare greens and stems.',
'Heat the cooked beans, chopped greens and the last 200 mL water with optional garlic. Mash with potato and ground peanuts when the beans reach 74 °C.',
'Flatten a thin layer of warm rice on each leaf. Add a spoon of mash and roll. Serve two per person with any extra rice and mash alongside. If leaves tear, layer everything in bowls.')
add('Tomato ribbon soup with rice',[50,30,120,90,100,0,95],3000,45,1.35,'Stockpot, jug, rice pot, whisk','2 g black pepper and 2 g oregano','Let the thin batter fall into moving broth to make tender strands.',
'Cook the rice for the side. Whisk flour and 440 mL water into a smooth batter. Transfer to a small jug with a spout.',
'Bring the remaining water to a boil with diced potatoes and thinly sliced stems. Simmer 12–15 minutes. Add crushed tomatoes, cooked soybeans and optional seasonings.',
'Stir the soup in one direction. Pour the batter in narrow ribbons into the bubbling broth, pausing so each ribbon can set before the next is added.',
'Add the greens and simmer at least 8 minutes until even the thickest ribbon is cooked through. Return to a boil, then divide into six bowls with the rice.')
add('Roasted potato and peanut rice platter',[0,36,260,113,50,39,131],420,57,2.12,'Two lined oven trays, rice pot, wide pan','4 g smoked paprika','Keep the potatoes in one layer, with a cut face touching the tray.',
'Heat the oven to 215 °C. Cut potatoes into small wedges, toss with 60 mL water and optional paprika, and spread on two lined trays.',
'Roast for 30–40 minutes until tender and browned, turning midway. Start the rice when the potatoes enter the oven.',
'Cook sliced stems with chopped tomatoes and half the remaining water for 6 minutes. Add cooked beans and greens. Cover and cook until the beans are hot throughout.',
'Blend half the peanuts with the remaining warm water for a dressing. Arrange the rice, greens and wedges on six plates. Spoon over the dressing and scatter the rest of the nuts.')
add('Peanut-stuffed skillet pockets',[30,0,0,0,0,50,0],175,35,.7,'Rolling pin, grinder, nonstick pan','1 g ginger and 1 g cinnamon','Leave a dry border around the filling to make a good seal.',
'Knead flour with 110 mL water. Cover for 12 minutes. Divide into twelve equal portions.',
'Grind the roasted peanuts to a thick paste. Stir in optional spices and up to 65 mL warm water. Divide into twelve small mounds.',
'Roll each dough piece into a thin circle. Place a mound on one side. Fold over and pinch the edges into a thin seam. Flatten gently.',
'Cook covered over medium-low heat for 4–5 minutes per side. Continue until the dough and seams are fully cooked and no raw flour remains. Serve two per person.')
