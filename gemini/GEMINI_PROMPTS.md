# The Friend of the People: Prompts for Gemini

Nine reference images, one per scene, are in this folder (`1_committee_day.jpg` to `9_committee_night.jpg`). Each is a simple placeholder drawing with every person and object exactly where its clickable spot sits in the game.

For each scene, give Gemini **the reference image**, then **the shared block below**, then **that scene's description**.

The layout must stay the same, so the clickable spots still land on the right things. If something drifts, open the game with `index.html?dev`, press the gear (top left), pick the scene, and tap each spot as it asks. Then use **Copy All** and paste the new `x`/`y` values into `index.html`.

If Gemini won't keep the very wide shape (about 3.2 to 1), ask it to *"keep the exact width and height of the attached image."* If that fails, let it make its widest image, then follow up with *"Extend this image to the left and right, keeping everything already in it unchanged."*

To fix one detail afterwards, give Gemini the painting with a short request, for example: *"Keep everything exactly the same, but make the old clerk's wig white and powdered."*

---

## Paste this first, every time

> Repaint the attached image as a detailed, realistic historical illustration, in the style of a high-quality painted museum or textbook illustration: natural light, rich textures, believable faces and clothing, warm painterly color.
>
> **Keep the composition exactly the same.** Every person and object must stay in the same position, at the same size, facing the same way, doing the same thing. Do not add, remove, or move any figure or object. Keep the same very wide panoramic shape (about 3.2 to 1).
>
> **Setting:** Paris and its surroundings in **July 1793**, during the French Revolution. Tall old Parisian houses of pale limestone and grey plaster with steep slate roofs, dormer windows, wooden shutters and hanging iron shop signs. Cobbled streets. Oil lanterns. Tricolour flags, cockades and red caps everywhere.
>
> **People:** Parisians of 1793 with a realistic range of skin tones, including some Black and mixed-race people where described. Working men (*sans-culottes*) wear long striped or plain trousers, short jackets, waistcoats, neckerchiefs and sometimes a red woollen cap. Middle-class men wear dark tailcoats, waistcoats, white cravats, and round hats or bicorne hats with a tricolour cockade. Hair is mostly unpowdered, short or tied back. Women wear long cotton dresses or skirts with aprons, a crossed white neckerchief (*fichu*) over the shoulders, and a white linen cap or a wide hat. Gendarmes and National Guards wear dark blue coats with red trim and white crossbelts, and bicorne hats. Faces should be expressive and dignified, never cartoonish.
>
> **Do not include:** the Eiffel Tower, the Arc de Triomphe, Sacré-Cœur, wide modern boulevards, gas or electric lamps, Napoleon, a guillotine, blood, wounds, or anything modern. The audience is students aged 12 to 15, so nothing gory or frightening.
>
> Do not add any writing, except the short inscriptions listed in the scene description.

---

## 1_committee_day.jpg: The Committee of General Security (dawn)

A grand old aristocratic salon in Paris, turned into a busy police office, at dawn. Pale gold early light comes through a tall window. Candles on the table have burned low after a sleepless night. The walls are carved wooden panelling, cream with tarnished gilding, and the royal fleur-de-lis emblems high up have been chiselled off, leaving rough pale scars. Tall stacks of cardboard files and bundles of papers tied with string are piled against the walls.

Left to right:
- A tall double door. Above it, a tricolour banner. In front of it, a gendarme in a blue coat and bicorne hat, holding a musket.
- A long wooden bench where three ordinary Parisians sit waiting with folded letters: a baker in a white apron, a woman in a cap, an old man.
- A big printed poster pinned to the panelling, headed DÉCRET, with two columns of small printed names.
- A large map of France on the wall, stuck with black pins round its edges and red pins inside.
- An old clerk at a high writing desk, holding a quill, with small spectacles, ink-stained sleeves and an old-fashioned white powdered wig (Gaspard).
- In the centre, a long table covered with green cloth, with burning candles. On it, from left to right: a folded letter with a blue seal; a small open wooden box holding a plain kitchen knife with a black handle (clean, no blood) and its plain sheath; a passport, a little gold watch, a thimble and a fan; several folded handwritten pages; and an official paper with a red wax seal.
- High on the wall above the table, a large round painted medallion: a woman in white holding a tall pike topped with a red cap (Liberty).
- A big, broad-shouldered man of about fifty with grey unpowdered hair, open collar, dark blue coat and a tricolour sash, gesturing warmly with one hand (Maubert).
- A small open travelling trunk on the floor, with folded clothes inside.
- A thin, dark, serious man of about forty-seven in a black coat, holding a black hat trimmed with black feathers under his arm (Fouquier-Tinville).
- A white marble bust of a Roman man (Brutus) on a pedestal.
- A tall window looking out over the formal garden of the Tuileries palace at dawn.

**Inscriptions:** on the banner over the door: UNITÉ, INDIVISIBILITÉ DE LA RÉPUBLIQUE. On the poster: DÉCRET.

## 2_paris_map.jpg: Paris, from the towers of Notre-Dame

A wide bird's-eye view of Paris in 1793, seen from the top of one of the towers of Notre-Dame, looking west on a bright summer day. A sea of grey slate roofs and pale stone houses stretches to green hills on the horizon. The river Seine runs from the foreground into the distance. Small figures, carts and boats in the streets and on the river.

Left to right:
- Far left, on a hill: the new white dome of the Panthéon.
- Left: the long grey roof of the old church of the Cordeliers.
- Below it, nearer: dense houses of the Left Bank, Marat's neighbourhood.
- A smaller hall with a tricolour flag (a neighbourhood section's meeting place).
- Left of centre: the tall bell tower and old church of the abbey of Saint-Germain-des-Prés.
- In the centre foreground: the island in the river, with the pointed medieval towers and spire of the old royal palace (the Palais de Justice and the Conciergerie).
- The Pont-Neuf, a stone bridge with arches crossing the river at the tip of the island, with an empty stone pedestal in the middle.
- In the far distance, centre: a pale road winding west over the hills toward Normandy.
- On the river, to the right: long flat washing boats roofed with canvas.
- Right of centre, along the river: the long palace of the Louvre and the Tuileries, with a big tricolour flag and trees in front.
- An elegant mansion near the Tuileries (the Committee's building).
- Right: the Palais-Royal, a big rectangle of buildings around a long green garden.
- Far right, on a green hill: the windmills of Montmartre.
- In the foreground along the bottom: the stone parapet of the Notre-Dame tower. Left of centre, a large bronze bell hanging from a wooden beam. Below the parapet, the tops of a row of stone statues of crowned kings.

**Inscriptions:** none.

## 3_marat_rooms.jpg: Marat's Rooms, rue des Cordeliers (morning)

A long view through a modest Paris apartment on the first floor, seen as if the walls between the rooms were open doorways, on a hot summer morning. Plain plastered walls, worn wooden floors, simple furniture. A sad, quiet mood. Nothing gory: the floor has been scrubbed clean.

Left to right:
- A dark stone staircase and landing. An older woman doorkeeper in an apron and white cap stands at the top, pointing.
- A broad man in a grey coat and round hat with a wooden yoke on his shoulders and two wooden water buckets (a water carrier).
- An anteroom. A young man in white shirtsleeves stands behind a table folding printed newspapers. Tied bundles of newspapers are stacked on the floor beside the table (Laurent Bas).
- A plain rush-seated chair lying broken on its side on the floor.
- A young woman of about twenty-eight in a black dress and black cap, pale and grieving but upright, holding a letter (Simonne Évrard).
- Through a doorway in the centre, a small narrow bathroom with patterned wallpaper. A copper bath shaped like a big slipper or boot, covered with a white sheet. A wooden plank lies across it like a desk, with a sheet of handwritten paper on it. Beside it, an upturned wooden crate used as a table, with an inkwell, a quill and a folded note. A printed map of France pinned on the wall.
- A study: wooden shelves full of old newspapers and books.
- A printed notice pinned to the wall.
- A small shelf with a glass prism and a brass instrument.
- A tall window with the shutters open, looking down on a crowd in the street.
- A police commissioner in a dark coat with a tricolour sash, standing behind a plain table, writing. On the table: a small banknote and a written report.

**Inscriptions:** none.

## 4_palais_royal.jpg: The Palais-Royal (afternoon)

The Palais-Royal in Paris on a sunny summer afternoon: a long garden with rows of clipped chestnut trees, in front of elegant stone arcades of shops, with tall windows above and a classical palace roof. Lively and crowded.

Left to right:
- A café with its name above the arcade, and little round tables and chairs set out.
- A shabby young man in striped trousers and a red cap, holding up a pamphlet and shouting.
- A barefoot girl of about twelve in a patched dress, apron and cap, one arm raised as she calls out the news.
- A printseller's window with small portraits pinned up.
- A small cutler's shop under the arcade, with a sign, and knives and scissors in the window. A nervous shopkeeper in shirtsleeves and an apron stands in front of it.
- A small group of strollers.
- In the garden: a tiny bronze cannon on a stone pedestal, with a round magnifying glass on a bracket above it.
- A tired, respectable woman of about thirty-five in a dark dress and cap, holding out a small bundle of silver spoons at a jeweller's window (Agathe Ribault).
- Painted slogan along the wall above the arcade.
- A money-changer's black board with rows of chalked prices.
- A cab driver in a long coat and round hat, holding a whip, beside a black two-wheeled hackney cab with the number 147 on its door and a tired brown horse.
- At the right end, a hotel doorway with a painted sign. A stout older woman with keys at her belt and arms folded (the hostess), and a young chambermaid in apron and cap holding a folded dress.

**Inscriptions:** over the café: CAFÉ DE FOY. Over the cutler's: COUTELIER. Along the wall: LIBERTÉ, ÉGALITÉ, FRATERNITÉ, OU LA MORT. On the hotel sign: HÔTEL DE LA PROVIDENCE. On the cab door: 147.

## 5_convention.jpg: The National Convention (day)

Inside the hall of the National Convention in the Tuileries palace: a long, tall hall lit by daylight. A public gallery runs along the top, packed with ordinary Parisians, men in red caps and women in white caps, some leaning over the rail. Tricolour drapery hangs below the gallery.

Left to right:
- Steep, high wooden benches rising on the left like a hillside, crowded with deputies in dark coats.
- At the top of the benches, by the gallery, a laundress in an apron and cap, pointing down eagerly (Marie Moulin).
- An oil painting in a gilded frame on the wall, showing a pale man lying on a bed, with a sword hanging over him on a thread.
- In the centre: a raised wooden president's desk with a small brass bell on it.
- In front of it, a speaker's rostrum draped with a tricolour. On it, a big grey-haired deputy with a tricolour sash speaks with one fist raised (Maubert).
- An usher in a blue coat holding a stack of freshly printed papers.
- A dignified deputy of about forty-five with a dark Provençal complexion, in a plain dark coat, holding out a letter, worried (Lauze de Perret).
- A heavy-set grey-haired clergyman in black, with a gold cross on his chest, arms spread in protest (Claude Fauchet).
- High up at the gallery rail, a slim lawyer of about thirty-seven in black, arms folded, watching (Chauveau-Lagarde).
- Two stone tablets on the wall, carved like the Ten Commandments, covered in small lettering, with an inscription beneath.
- A small, neat man in a green-striped coat with powdered hair, seated, writing (Robespierre).

**Inscriptions:** beneath the tablets: DÉCLARATION DES DROITS DE L'HOMME

## 6_vernon.jpg: The Road to Normandy, near Vernon (dawn)

The French countryside west of Paris at early morning, with golden light, wheat fields, a pale dirt road, poplars and gentle green hills. A small army camp near the river Seine.

Left to right:
- A stone post house with a slate roof and a sign over the door.
- A heavy yellow-and-black public stagecoach of the 1790s (a *diligence*) with luggage on the roof.
- A burly coachman in a long caped coat and round hat, holding a whip.
- A nervous young man of about twenty-two in a green tailcoat, holding his hat in both hands (Hippolyte).
- A small stone milestone beside the road, with an inscription.
- A townsman in a red cap and a leather apron, gesturing (the Vernon gunner), with a small old bronze cannon on wooden wheels in front of him.
- Three young prisoners in rumpled blue National Guard coats sitting on stools in the grass. The one in the middle, a fair-haired boy of about nineteen, looks up (Jean-Baptiste Hue).
- A camp table holding a printed poster, a leather satchel spilling letters, and a long handwritten list.
- A Republican officer in a blue coat with gold epaulettes and a bicorne hat, arms folded.
- A Black soldier of about twenty-five in a blue National Guard coat and bicorne, with a musket on his shoulder (Corporal Bellegarde).
- A peasant woman in a brown dress, apron and white cap, holding a sickle, beside sheaves of wheat.
- The river Seine with a flat-bottomed barge loaded with barrels.
- Far right, on a hill among trees: a small grey château.

**Inscriptions:** on the post house sign: POSTE AUX CHEVAUX. On the milestone: PARIS 19 L.

## 7_abbaye.jpg: The Abbaye Prison (afternoon)

Inside an old stone prison in Paris that was once part of a monastery, in the afternoon. Thick whitewashed stone walls, a vaulted ceiling, worn flagstones. On the left, a corridor; in the middle, a small cell seen through its open wall; on the right, an arch to a courtyard. A calm, serious mood, not frightening.

Left to right:
- A heavy jailer with a big ring of iron keys, standing behind a table with a large open register book.
- A thin, sly-looking prisoner in a shabby coat, arms folded, leaning in the corridor (the prison spy).
- A heavy wooden door studded with iron, standing open.
- Inside the cell: a young gendarme in a blue coat on a stool just inside the door, holding his hat on his knee.
- A young woman of about twenty-four, with chestnut hair under a simple white linen cap, in a plain light grey-striped dress with a white fichu, seated very straight on a chair and writing with a quill. Her face is calm, intelligent and composed (Charlotte Corday).
- A small wooden table beside her, with an inkwell and several folded letters.
- A small high barred window with a patch of blue sky and a shaft of light.
- A narrow straw mattress with a grey blanket.
- Through an arch on the right, an empty, quiet stone courtyard with weeds between the paving stones.

**Inscriptions:** none.

## 8_cordeliers_night.jpg: The Cordeliers, Marat Lies in State (night)

The inside of an old Gothic church at night, stripped of its religious decoration and hung with tricolour bunting: the meeting hall of the Cordeliers Club. Candles and torches give warm orange light and smoke. A solemn, emotional crowd fills the back of the nave.

Left to right:
- A street hawker in striped trousers and a round hat, with a tray of little tin medallions.
- A sans-culotte in a red cap standing on a chair, one arm raised, crying out to the crowd.
- A tall, striking woman of about twenty-eight in a white dress with a tricolour sash and a red cap, one arm raised (Claire Lacombe).
- A girl of seventeen in a striped dress with a tricolour sash and a red cap, holding flowers, with tears on her face (Margot).
- A grieving young woman in black at the foot of the platform (Simonne Évrard).
- In the centre, on a high wooden platform with steps, a bier draped in a tricolour flag and surrounded by candles. On it lies a man with a white cloth tied round his head, covered up to the chest by the flag, his face calm and peaceful, one arm resting outside holding a pen, seen from a respectful distance. No wounds, no blood.
- Beside the platform, an empty copper slipper-shaped bath on a low stand, with a plain wooden crate beside it.
- A painter of about forty-five with dark hair and a slightly swollen cheek, holding a sketchbook (Jacques-Louis David).
- An empty decorated golden urn on a small table.
- A big grey-haired deputy with a tricolour sash, gesturing (Maubert).
- An old man in a plain dark coat, without a wig, half turned away (Gaspard).
- A tall pointed Gothic window with the moon outside.

**Inscriptions:** on a big banner over the bier: MARAT, L'AMI DU PEUPLE

## 9_committee_night.jpg: The Committee by Night

The same grand salon as scene 1 (the Committee of General Security), now **after midnight**, empty and still. Moonlight comes in silver-blue through the tall window. The only warm light is one lantern and one candle. Long shadows. Quiet and secret, but not frightening.

Left to right:
- The tall double door, closed. A gendarme fast asleep on a bench beside it.
- The printed poster headed DÉCRET, with a few names crossed out and two names added below by hand in red ink.
- An iron stove with a tall black pipe, its door open, a half-burned scrap of paper beside it.
- An old clerk in a white powdered wig and spectacles, holding up a small lantern (Gaspard).
- Two small folded papers on the floor-level corner of the table.
- The long green-covered table, now tidy, with a single document laid out in a pool of candlelight.
- A heavy desk with a drawer pulled open, full of printed forms.
- A chair with a black leather portfolio on it and a black hat with black feathers resting on top.
- A handwritten statement on a small side table.
- A gilt wall clock showing a quarter to two.
- The white marble bust of Brutus in the moonlight.
- The tall window looking out over the dark Tuileries garden under the moon.

**Inscriptions:** on the poster: DÉCRET. Handwritten under it: LAUZE DE PERRET, FAUCHET.

---

## Optional: cover image

No reference image. A square painting.

> A square painted historical illustration for a game cover, in a realistic museum-illustration style with dramatic candlelight. Paris, July 1793. A young lawyer in a dark coat, a tricolour cockade on his hat, seen from behind and to one side, stands at a long table covered with papers. In front of him, in the light of a single candle, lies an official document with a blank space for a signature, and a quill. Across the table, half in shadow, two men watch him: a big grey-haired man with a tricolour sash, and a thin man in black holding a hat with black feathers. Through a tall window behind them, the roofs of Paris at night. No text, no guillotine, nothing gory.
