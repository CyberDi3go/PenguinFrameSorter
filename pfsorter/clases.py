"""Frases que describen cada tema para la red de imagen. Tabla fija.

Cada línea es un grupo de frases parecidas. Un tema puntúa por su mejor grupo.
Nothing here comes from a collection, from OCR or from what a person types.
util/clases.py turns this table and a public training set into one small
matrix per model. At run time only the order of the groups matters.
"""

GRUPOS=(
 # Perros / Dogs
 (12,("a photo of a dog", "a pet dog", "a close-up of a dog")),
 (12,("a puppy", "a small dog")),
 (12,("dogs playing outside",)),
 # Gatos / Cats
 (221,("a photo of a cat", "a pet cat", "a close-up of a cat")),
 (221,("a kitten",)),
 (221,("a cat sleeping at home",)),
 # Loros / Parrots
 (13,("a photo of a parrot", "a colorful parrot", "a macaw")),
 (13,("a cockatiel", "a cockatoo")),
 (13,("a budgie", "a lovebird", "a parakeet")),
 (13,("a parrot in a cage", "a pet parrot")),
 # Otras aves / Other birds
 (14,("a photo of a bird", "a small wild bird on a branch", "a songbird")),
 (14,("a duck", "a swan", "a goose on the water")),
 (14,("an owl", "an eagle", "a bird of prey")),
 (14,("a seagull", "a seabird")),
 (14,("a chicken", "a rooster")),
 (14,("a bird flying in the sky",)),
 # Otros animales / Other animals
 (229,("a photo of a wild animal", "an animal at the zoo")),
 (229,("a horse", "a cow", "sheep in a field")),
 (229,("an elephant", "a lion", "a monkey", "a bear")),
 (229,("an insect", "a butterfly", "a beetle")),
 (229,("a fish", "fish in an aquarium")),
 (229,("a lizard", "a turtle", "a snake", "a frog")),
 (229,("a rabbit", "a squirrel", "a hamster")),
 (229,("a deer", "a goat")),
 # Caras y retratos / Faces and portraits
 (1,("a photo of a person", "a portrait of a person", "a close-up of a human face")),
 (1,("a selfie", "a selfie of two friends")),
 (1,("a photo of a child", "a photo of a baby")),
 (1,("an old family photograph of a person", "a man posing for a photo", "a woman posing for a photo")),
 # Grupos y fiestas / Groups and parties
 (211,("a group of people posing together", "a group photo", "a team photo")),
 (211,("a large crowd of people", "a crowd in the street")),
 (211,("a family photo with several people", "friends together at a table")),
 (211,("a concert", "a band playing on stage", "a musician performing on stage")),
 (211,("a crowd at a music festival", "stage lights")),
 (211,("a wedding", "a bride and groom")),
 (211,("a party", "a birthday celebration", "a parade")),
 (211,("people playing sports", "an athlete competing", "a sports match")),
 (211,("a soccer match", "a football game", "a basketball game", "a tennis player")),
 (211,("a runner in a race", "a cyclist in a race")),
 (211,("surfing", "skiing", "ice hockey")),
 (211,("a ball and a racket",)),
 # Montaña / Mountains
 (232,("a mountain landscape", "a photo of mountains", "a mountain peak")),
 (232,("a hiking trail in the mountains", "hills and a valley")),
 # Playa y mar / Beach and sea
 (231,("a photo of a beach", "a sandy beach by the sea")),
 (231,("the seashore with waves", "a rocky coast", "the sea")),
 (231,("a tropical island with clear water",)),
 # Nubes y cielo / Clouds and sky
 (234,("a photo of a sunset", "the sky at sunset", "an orange sky at dusk")),
 (234,("a silhouette against the sunset", "a sunrise")),
 (234,("clouds in the sky", "a photo of the sky with clouds", "a cloudy sky")),
 (234,("storm clouds", "a lightning storm")),
 (234,("a rainbow in the sky",)),
 # Flores y plantas / Flowers and plants
 (233,("a photo of a flower", "a close-up of flowers", "flowers in a garden")),
 (233,("a potted plant", "a houseplant", "a bonsai tree")),
 (233,("a cactus", "succulent plants", "green leaves")),
 (233,("a bouquet of flowers in a vase",)),
 # Naturaleza y viajes / Nature and travel
 (8,("a photo of a forest", "a path through the woods", "trees in a forest")),
 (8,("a stream in the forest", "a dense jungle")),
 (8,("a snowy landscape", "a photo of snow", "a winter scene covered in snow")),
 (8,("people playing in the snow", "skiing on a snowy slope")),
 (8,("a wide natural landscape", "a photo of the countryside", "a green field")),
 (8,("a lake", "a river", "a waterfall")),
 (8,("a desert landscape",)),
 # Astrofotografía / Astrophotography
 (235,("an astrophotography image", "a photo of the night sky full of stars", "the milky way")),
 (235,("a galaxy photographed through a telescope", "a nebula", "a star cluster")),
 (235,("a photo of the full moon", "the surface of the moon", "a lunar eclipse")),
 (235,("the planet Saturn", "the planet Jupiter through a telescope", "the sun with sunspots")),
 (235,("a black photo with a single tiny white dot", "a small bright star on a black background", "a blurry planet seen as a small dot on black")),
 # Cohetes / Rockets
 (236,("a rocket launch", "a rocket lifting off", "a rocket on the launch pad")),
 (236,("a space shuttle", "a spacecraft", "a satellite in space")),
 (236,("an astronaut in a space suit", "a rocket engine")),
 # Telescopios / Telescopes
 (237,("a telescope", "an astronomical telescope on a tripod", "a photo of a telescope in a garden")),
 (237,("a refractor telescope with an equatorial mount", "a Newtonian reflector telescope", "a Dobsonian telescope")),
 (237,("a telescope eyepiece", "an astronomy camera attached to a telescope")),
 (237,("an observatory dome",)),
 # Calles y edificios / Streets and buildings
 (241,("a photo of a city", "a city skyline", "a street with buildings")),
 (241,("a photo of a building", "the facade of a house", "a skyscraper")),
 (241,("a church", "a castle", "a historic monument")),
 # Interiores / Indoors
 (243,("the interior of a room", "a living room with a sofa", "a furnished room")),
 (243,("a kitchen", "a bedroom", "a bathroom")),
 (243,("the inside of a restaurant", "the inside of a hall")),
 # Coches / Cars
 (261,("a photo of a car", "a parked car", "a sports car")),
 (261,("a truck", "a van", "a bus")),
 (261,("the dashboard of a car", "a car engine", "a car wheel")),
 # Motos y bicis / Motorbikes and bikes
 (262,("a motorcycle", "a parked motorbike", "a scooter")),
 (262,("a bicycle", "a mountain bike")),
 # Aviones / Planes
 (263,("an airplane", "an airplane on the runway", "an airplane in the sky")),
 (263,("a helicopter",)),
 (263,("a military jet",)),
 (263,("the wing of an airplane seen from the window",)),
 (263,("a drone quadcopter",)),
 # Barcos y trenes / Boats and trains
 (264,("a boat", "a sailing boat", "a ship at sea")),
 (264,("a train", "a locomotive", "a tram")),
 # Ordenadores y servidores / Computers and servers
 (5,("a photo of a computer", "a laptop on a desk", "a desktop computer setup")),
 (5,("a computer monitor", "a desk with several monitors")),
 (5,("a gaming PC with RGB lights", "a PC tower case", "the inside of a desktop PC")),
 (5,("a server rack", "rack servers in a data center", "a home server", "a network switch in a rack")),
 # Periféricos y audio / Peripherals and audio
 (251,("a computer keyboard", "a mechanical keyboard", "a close-up of keyboard keys")),
 (251,("a computer mouse", "a gaming mouse")),
 (251,("a microphone", "a studio microphone on a boom arm", "a condenser microphone")),
 (251,("headphones", "a gaming headset", "wireless earbuds")),
 (251,("a loudspeaker", "a pair of speakers", "an audio interface", "an audio mixer")),
 (251,("a webcam",)),
 # Impresión y diseño 3D / 3D printing and design
 (256,("a 3D printer", "a 3D printer printing a plastic object", "a spool of 3D printer filament")),
 (256,("a 3D printed object", "a plastic 3D print with visible layer lines", "3D printed parts")),
 (256,("a 3D model in CAD software", "a 3D model in slicer software", "an untextured 3D render of a part")),
 # Componentes / Components
 (255,("a graphics card", "a GPU with fans")),
 (255,("a hard disk drive", "a solid state drive", "an open hard drive")),
 (255,("a motherboard", "a circuit board", "a printed circuit board with chips")),
 (255,("a computer processor", "a CPU chip", "memory modules")),
 (255,("a CPU cooler", "a PC power supply", "a computer fan")),
 (255,("electronic components", "a Raspberry Pi", "an Arduino board")),
 # Cables y conectores / Cables and connectors
 (254,("a cable", "tangled cables", "a bundle of wires")),
 (254,("an electrical connector", "a USB connector", "an HDMI cable", "a plug")),
 (254,("ethernet cables", "network cables plugged into a switch")),
 (254,("electrical wiring", "a power strip", "a fuse box", "an electrical outlet")),
 (254,("a cable adapter", "a phone charger")),
 # Aparatos / Devices
 (253,("an electronic device", "an electronic gadget")),
 (253,("an air conditioner", "an air conditioning unit on a wall", "an outdoor air conditioner unit")),
 (253,("an electric fan", "a heater", "a boiler")),
 (253,("a printer", "a 3D printer", "a scanner")),
 (253,("a television", "a remote control", "a projector")),
 (253,("a mobile phone", "a smartphone held in a hand", "a tablet")),
 (253,("a photo camera", "a camera lens")),
 (253,("a washing machine", "a refrigerator", "a microwave oven", "a vacuum cleaner")),
 (253,("a wifi router", "a multimeter", "an oscilloscope")),
 # Juegos / Games
 (6,("a screenshot of a video game", "video game gameplay", "an in-game screenshot")),
 (6,("a 3D video game scene", "a video game character")),
 (6,("a 2D puzzle game", "a mobile game level")),
 (6,("a video game with a health bar and a minimap",)),
 # Consolas y mandos / Consoles and controllers
 (252,("a video game controller", "a gamepad", "a joystick")),
 (252,("a video game console", "a PlayStation console", "an Xbox console")),
 (252,("a handheld game console", "a Nintendo Switch", "a Game Boy")),
 (252,("a video game cartridge", "a video game case", "an arcade machine")),
 # Capturas / Screenshots
 (4,("a screenshot of a computer desktop", "a screenshot of a desktop application", "a screenshot of a software window")),
 (4,("a screenshot of a website", "a screenshot of a web page in a browser")),
 (4,("a screenshot of a spreadsheet", "a screenshot of a text editor", "a screenshot of a terminal with code")),
 (4,("a screenshot of a mobile phone app", "a smartphone screenshot", "an Android screenshot")),
 (4,("a screenshot of a chat conversation on a phone", "a screenshot of phone settings")),
 (4,("a screenshot of the home screen of a phone",)),
 # Memes / Memes
 (9,("an internet meme", "a meme with a funny caption", "a funny picture with big white text")),
 (9,("a reaction meme with text at the top", "a meme template with captions")),
 # Dibujos / Drawings
 (271,("a drawing", "a pencil sketch", "a line drawing")),
 (271,("a cartoon", "a comic book page", "an anime character")),
 (271,("a digital illustration", "a cartoon character")),
 # Papeles / Papers
 (7,("a scanned document", "a printed page of text", "a page of a report")),
 (7,("a scientific paper", "a page with a table and paragraphs of text")),
 (7,("a letter", "a printed form")),
 (7,("a map", "a street map", "a map of a city")),
 (7,("a world map", "a globe")),
 (7,("a GPS navigation map", "a topographic map")),
 (7,("a chart", "a bar chart", "a line graph")),
 (7,("a pie chart", "a scatter plot", "an infographic with data")),
 (7,("a data visualization",)),
 # Apuntes / Notes
 (273,("handwritten notes", "a page of handwriting", "a handwritten letter")),
 (273,("a notebook page with handwritten notes", "handwritten math on paper")),
 (273,("writing on a whiteboard", "writing on a blackboard")),
 # Recibos / Receipts
 (272,("a receipt", "a photo of a shopping receipt", "a store receipt with prices")),
 (272,("an invoice", "a printed bill with a total")),
 # Comida y bebida / Food and drink
 (10,("a photo of food", "a plate of food", "a homemade meal")),
 (10,("a pizza", "a burger with fries")),
 (10,("a cake", "a dessert", "baked goods")),
 (10,("sushi", "a bowl of noodles", "a salad")),
 (10,("fruit and vegetables",)),
 (10,("a photo of a drink", "a glass with a drink")),
 (10,("a cup of coffee", "a cup of tea")),
 (10,("a glass of beer", "a glass of wine")),
 (10,("a cocktail", "a glass of juice")),
 # Herramientas / Tools
 (282,("a tool", "hand tools", "a set of tools on a workbench")),
 (282,("a screw", "screws and bolts", "a pile of nails")),
 (282,("a screwdriver", "a wrench", "pliers", "a hammer")),
 (282,("a power drill", "a saw", "an angle grinder")),
 (282,("a toolbox", "a soldering iron")),
 # Cajas y paquetes / Boxes and parcels
 (283,("a cardboard box", "a stack of cardboard boxes")),
 (283,("a package", "an open box with a product inside", "a product box")),
 (283,("a shipping label on a parcel", "a plastic storage box")),
 # Otros objetos / Other objects
 (281,("a pair of shoes", "a boot")),
 (281,("a watch", "a clock")),
 (281,("jewellery", "a ring", "a necklace")),
 (281,("coins", "banknotes")),
 (281,("scissors", "a knife")),
 (281,("a piece of clothing", "a hat", "a shirt")),
 (281,("a bag", "a suitcase")),
 (281,("a toy", "a doll", "a stuffed animal")),
 (281,("a musical instrument", "an organ", "a drum")),
 (281,("an umbrella",)),
 (281,("a pen", "pencils")),
 (281,("a kitchen utensil", "an empty glass")),
 (281,("a household object on a table", "a product photo on a white background")),
 (281,("a piece of furniture", "a chair")),
 (281,("a bottle", "a medicine box")),
 (281,("a candle in the dark", "a flame")),
 # Minerales y fósiles / Minerals and fossils
 (284,("a mineral specimen", "a cluster of crystals", "a geode")),
 (284,("a rock sample", "a stone held in a hand", "a collection of rocks")),
 (284,("a meteorite", "a polished slice of a meteorite", "a piece of an iron meteorite")),
 (284,("a fossil", "a trilobite fossil", "an ammonite fossil")),
 (284,("a dinosaur skeleton in a museum", "a fossil skull")),
 # Documentos sensibles / Sensitive documents
 (11,("an identity card", "a passport page", "a driving licence")),
 (11,("a credit card", "a bank card")),
 (11,("a bank statement", "a payslip")),
 (11,("a medical report", "a prescription")),
 # Ninguno. Compiten con los temas y no crean carpeta.
 (0,("fabric texture", "a geometric pattern", "an abstract pattern")),
 (0,("a stone wall", "a wooden surface", "a close-up of rock")),
 (0,("a blank image", "a solid color", "a very dark blurry photo")),
 (0,("a sign with text", "a logo")),
 (0,("a blurry photo of the floor", "an accidental photo")),
 (0,("a blurry out of focus image",)),
)
