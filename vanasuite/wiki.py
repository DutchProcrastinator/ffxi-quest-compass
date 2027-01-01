"""Links to BG Wiki pages for names in the guide's texts, and the wiki's own texts. No GUI code here."""
import json
from pathlib import Path
from urllib.parse import quote

BASE = "https://www.bg-wiki.com/ffxi/"
LICENCE = "https://creativecommons.org/licenses/by-nc-sa/"
# People, monsters and items in the quest files. Zones and quests are added by the guide.
TERMS = """Ancient Lumber, Chai, Colorful Hair, Desert Venom, Eastern Pottery, Goblin stew 880, Gold Thread, Irmik Helvasi, Jadagna -1, Januwiyah -1, Jug of Mary's Milk, Lamian Armlet, Lamian Kaman -1, Macuahuitl -1, Mamool Ja Collar, Mythril Pick +1, Plumbago, Qutrub Gorget, Sleeping Potion, Slice of Hare Meat, Tariqah -1, Tincture, Troll Pauldron, Troll Vambrace, ahtapot, angelstone, animal glue, baked popoto, balloon cloth, beeswax, block of animal glue, bottle of Ahriman Tears, bottle of Sieglinde Putty, bowl of Goblin Stew 880, bowl of Goblin stew 880, bowl of Whitefish Stew, bowl of Wisdom Soup, bowl of sutlac, bunch of Grauberg Greens, bunch of Wild Pamamas, cermet chunk, cilice, clump of Boyahda Moss, clump of Windurstian Tea Leaves, darksteel ingot, dhalmel leather, electrum ingot, flask of holy water, gold ingot, gorget, goshenite, handful of Pugil Scales, high-quality eft skin, holy water, honey, iolite, istakoz, istavrit, istiridye, jar of Umbril Ooze, land crab meat, linen cloth, lizard tail, loaf of White Bread, mercanbaligi, mythril ingot, orichalcum ingot, oxblood orb, painite, peiste leather, peridot, piece of Mahogany Lumber, piece of Rosewood Lumber, pile of answer sheets, pinch of Bomb Ash, pinch of Twinkle Powder, pod of Blue Peas, pot of San d'Orian Tea, pot of honey, pot of white honey, rabbit hide, ram leather, set of Fish Bones, shakudo ingot, shall shell, sheet of Vellum, sheet of parchment, silk cloth, silk thread, slice of Coeurl Meat, slice of Dhalmel Meat, slice of land crab meat, sprig of Mistletoe, square of Foulard, square of Griffon Leather, square of Lynx Leather, square of Moblinweave, square of Rainbow Cloth, square of balloon cloth, square of bugard leather, square of cilice, square of dhalmel leather, square of linen cloth, square of oil-soaked cloth, square of peiste leather, square of ram leather, square of silk cloth, square of smilodon leather, square of velvet cloth, square of wool cloth, steel ingot, stick of Cinnamon, stick of Selbina Butter, strip of Meat Jerky, sunsand, sutlac, tiger leather, turquoise, vellum, velvet cloth, vial of Beastman Blood, vial of Puppet's Blood, vial of Slime Oil, white honey, wool cloth,
Crossbow Bolt, Manticore Leather, Orc Helmet, Orc Pauldron,
Ahtapot, Ancients' Key, Aquamarine, Balrahn's Eyepatch, Banishing Charm, Bastore Sardine, Bastore Sweeper, Black Ink, Blue
Mage's Testimony, Bottle of Illuminink, Broken Lu Shang's Rod, Bubbly Water, Chunk of Lufet Salt, Chunk of Tin Ore, Cobalt
Jellyfish, Corsair's Testimony, Cup of Chai, Damp Scroll, Dangruf Stone, Desert Light, Dragon Fruit, Eastern Gem, Egil's Torch,
Elder Branch, Eye of Nept, Flask of Sleeping Potion, Frayed Arrow, Garnet, Heavy Quadav Backplate, Heavy Quadav Chestplate,
Hecteyes Eye, Hydrangea, Hydrogauge, Imp Wing, Imperial Bronze Piece, Imperial Gold Piece, Imperial Mythril Piece, Imperial
Silver Piece, Istakoz, Istavrit, Istiridye, Jadeite, Kodachi of Trials, Kuftal Coffer Key, Light Cluster, Lump of Bomb Steel,
Lump of Oriental Steel, Mercanbaligi, Merrow Scale, Meteorite, Mini Tuning Fork of Fire, Mumeito, Mythril Beastcoin, Mythril
Pick, Northern Fur, Oak Pole, Parchment, Pepperoni, Piece of Ancient Lumber, Piece of Eastern Pottery, Pinch of Valkurm Sunsand,
Rain Lily, Rust 'B' Gone, Rusty Leggings, Rusty Medal, Rusty Subligar, Saber Shoot, Sacred Branch, Sacred Sprig, Sarameya's
Hide, Sheep Leather, Sheet of Parchment, Sheet of Vellum, Shell Bug, Silk Thread, Siren's Tear, Slab of Plumbago, Soil Gem, Soil
Geode, Southern Mummy, Spool of Gold Thread, Spool of Opal Silk, Sunstone, Sutlac, Tachi of Trials, Tinnin's Fang, Tremorstone,
Tuft of Colorful Hair, Tyger's Tail, Vial of Desert Venom, Walnut, Pot of White Honey, Adelbrecht, Amaura, Blatherix, Cernunnos,
Cernunnos Bulb, Decrepit Gnole, Elixir, Engelhart, Fusty Gnole, Galarhigg, Gebhardt, Gentle Tiger, Gnole Claw, Gold Beastcoin,
Holy Water, Iron Eater, Leadavox, Lobison, Lynx Meat, Nyumomo Doll, Pagdako, Raustigne, Roderich, Solitary Ant, Turlough,
Wandering Saplings, Wolfram, Cavernous Maw, Count Borel's letter, Radford, Velda-Galda, Underpass hatch key, Jeunoan Flag,
One-eyed Gwajboj, Biggorf, Dabih Jajalioh, Goblin Belt, Goblin Mess Tin, Goblin Mushpot, Goblin Skirmisher, Paul, Pawkrix,
Twinkle Powder, Upih Khachla, Wilhelmina, Arch Ahriman, Elixir Tank, Five Moons, Flare grenade, Volker, Shadow bug, Cait Sith,
Cait Sith Aon, Cait Sith Ceithir, Cait Sith Coig, Cait Sith Naoi, Cait Sith Seachd, Cait Sith Tri, Lilisette, Portia, Count
Halphas, Dark Demon, Aurfet, Corseihaut, Farouel, Oxblood Orb, Rongelouts N Distaud, Vichauxdat, Aroma bug, Firesand, Goblin
Reaver, Ratstail Explosive, Umbra bug, Beeswax, Hoarfang, Red Axe, Red Textile Dye, Super Reraiser, Fourth Staff, Halver,
Areebah, Lilac, Magelight signal flare, Vile Elixir, Vile Elixir +1, Powder Boots, Count Bifrons, Distress signal flare, Aquila,
Haudrale, Curio Vendor Moogle, Displaced Block, Rakke, Rikke, Rokke, Sanctus Rosary, Excelsis Ring, Gargouille Warden, Marquis
Amon, Zeid, Abioleget, Bertenont, Thierride, Fey stone, Lightsworm, Monberaux, Nightmare Vase, Overlord Bakgodek, Tzee Xicu the
Manifest, Za'Dha Adamantking, Amalasanda, Ground Wasabi, Holy Basil, Jabbar, Rice Vinegar, Veridical Conflux, Ancient Quadav,
Gold Quadav, Lou Carcolh, Punch Bug, Vajra Quadav, Ronfaure dawndrop, Lilith, Lilith Ascendant, Elemental Gyves, Primal glow,
Wedding invitation, Moonshade Earring, Philosopher's Stone, Tales' Beginning, Naillina, Numi Adaligo, Abelard, Ekokoko, Huge
Wasp, Pygmaioi, Bee Pollen, Mandragora Dewdrop, Copper Voucher, Gilgamesh's introductory letter, Pacomart, Tonasav, Reisenjima
Sanctorium orb, Rhapsody in White, Shattered Telepoint, Lion, Kupipi, Cipher: Halver, Cipher: Semih, Undulating Confluence,
Ophiotaurus, Rhapsody in Umber, Cipher: Lion II, Iroha, Shadow Lord, Mousse, Marilleune, Siren, Rhapsody in Azure, Cipher: Zeid
II, Gilgamesh, Cipher: Tenzen II, Mystic Retriever, Cipher: Prishe II, Faursel, Boarding permit, Tenzen, Imperial Whitegate,
Cipher: Nashmeira II, Abquhbah, Cipher: Abquhbah, Aphmau, Nadeey, Walahra Temple, The Rider Cometh, Shararat Teahouse, Chamber
of Passage, Nyzul Isle Staging Point, Copper A.M.A.N. Voucher, Imperial Army I.D. tag, Nyzul Isle Investigation, Cipher:
Lilisette II, Warp Ring, Instant Warp, Cetus, Beef Stewpot, Spicy Cracker, Zaru Soba, Jakoh Wahcondalo, Grav'iton, Rhapsody in
Emerald, Siren's plume, Crag of Holla, Crag of Dem, Crag of Mea, Shantotto, Most curious curio, Cid, Dremi, Eschan Droplets,
Balamor, Cipher: Balamor, Dimensional Portal, Cipher: Selh'teus, motionless plume, Rhapsody in Mauve, Ploh Trishbahk,
Rigobertine, Erminold, Eternal flame, Vial of untainted holy water, Piece of a stone wall, Weather vane wings, Levil, Pioneers'
Coalition, Sainene, Stout Weir, Broken fuse, Lerene, Ancestral Cloth, Starblessed scale, Silvery plate, Moontouched scale,
Sunkissed scale, World Tree sapling, Ergon Locus, Masad, Cipher: Iroha, Imprimatur, Arciela, Pristine hair ribbon, Bight
Uragnite, Twigtrip Lapinion, Dimensional compass, Rhapsody in Fuchsia, Dim. Ring (Dem), Waterway facility crank, Berghent,
Teodor, Flavors of Our Lives, Mummers' Coalition, Chalvava, Box of Adoulinian tomatoes, Bayld, Eft Skin, Manticore Hair, Buffalo
Horn, Buffalo Leather, Shiftrix, Map of Reisenjima, Mollifier, Cumulus Masque +1, Tuft of golden fur, Silent Oil, Prism Powder,
Kipligg, Couriers' Coalition, Tintinnabulum, Elmric, Esha'ntarl, Ashen stratum abyssite III, Note detailing seditious plans,
Drained orb, Obstreperous Panopt, Ascended Panopt, Founder king's orb, Breath of the avatars, Yorcia's tear, Rosulatia's pome,
Sickle, Aureate ball of fur, Brenton, Dinner invitation, Dimmian, Wegellion, Scouts' Coalition, Sajj'aka's protective ward,
Rhapsody in Ochre, Sempurne, Shinryu, Cait Sith's whisker, Waypoint, Watercrafting, Climbing, Demolishing, Rhapsody in Puce,
Pioneer's Badge, Map of Adoulin, Task Delegator, Darcia, Geomagnetron, Soul siphon, Eppel-Treppel, Perfervid Naraka, Ascended
Naraka, Yefafa, Vainrachault, Order Up, Reja Ygridhi, Celennia Memorial Library card, Patient Snake, Umbril, Adoulinian charter
permit, Lasthenes, Jammer Leech, Tribulens, Hippogryph, Adoulin's Refuge, Arciela's Grace, Ygnas's Resolve, Card Jailer Teodor,
Cloud of Darkness, Phoenix's blessing, Scintillating Rhapsody, Cipher: Iroha II, Oscairn, Peacekeepers' Coalition, Yeggha
Dolashi, Metus, Extradimensional scar, Song of hope, Cipher: Arciela II, Yeggha Dolashi, Tuffle-Buffle, Musto-Rusto, Jorin,
Svenja, Guffawshroom, Sickle, Tevigogo, Peladi Shalmohr, Anastasi Earring, Burana Earring, Gelos Earring, Hija Earring, Rising
Solstice, Western Adoulin patrol route, Zaoso, Clemmar, Kongramm, Virsaint, Shipilolo, Dangueubert, Nylene, Waypoint, Bayld,
Geomancer, Sylvie, Felmsy, Velkk Mask, Velkk Necklace, Merleg, Fleuricette, Ionis, F.A.I.L. badge, Sky blue pome, Sun yellow
pome, Leafkin Cap +1, Pudith, Umbril Ooze, Bloodmoon Umbril, Appetent Umbril, Roskin, Polished Pebble, Weathered Haverton hat,
Forgotten memory, Palomel, Frontier Soda, Bernegeois, Wegellion, Quwi Orihbhe, Elder wooden box, Imprint device S, Nikkhail,
Javolio, Pickaxe, Royal fiat banning colonization, Copy of the alliance agreement, Record of the 17th Assembly, Ulbukan
navigation chart, Ulbuconut Milk, Greebly, Amaury, Louisareaux, Fontis Xanira, Sivalda, Nhili Uvolep, Hades (Second Form),
Arciela, Teodor, Awakened crystallized psyche, Mummers' Coalition, Tarutaru Sauce invoice, Defliaa, Hujette, Flapano, Malgrom,
Tarutaru Sauce receipt, Westerly Breeze, Vegetable Gruel, Medicinal Gruel, Cursed Beverage, Ploh Trishbahk, Adoulin's Refuge,
Arciela's Grace, Ygnas's Resolve, Hastily scribbled note, Pristine hair ribbon, Consummate simulacrum, Waterway Pugil, New Moon
Bats, Yocile, Elshimo Coconut, Ghemi Sinterilo, Borghest, Chanteillie, Urunday Lumber, Damascus Ingot, Fire Crystal, Audibert,
Corpo-Vorpo, Barenngo, Dewalt, Rusted pickaxe, Insect Ball, Bataron, Belaboring Wasp, Saffron, Saffron Blossom, Wind Crystal,
Barnacle, Carrier Crab Carapace, Barnacle Crab, Depthswalker Crab, Sabiki Rig, Shrimp Lure, Mussel, Robber Rig, Rogue Rig,
Crayfish Ball, Flapano's Paella, Behsa Alehgo, Erfimia, Galdeo, Clautaire, Hunk of bedrock, Green Thumb Moogle, Full Fields,
Chalvava, Bottle of fertilizer X, Berghent, Masad, Blightberry, Floralie, Tallula, Eppel-Treppel, Hennebloom leaf, Trbl. Sickle,
Alienor, Anastase, Jillia, Zurko-Bazurko, Wistful Bison, Tray of Adoulinian delicacies, Small bag of Adoulinian delicacies,
Elmric, "Logging", Wisdom Soup, Frost Turnip, Slime Oil, Tibelda, Odoba, Jovial Ahriman, Homiliary, Saldinor, Pioneer's Badge,
Twitherym Wing, Twitherym, Andreine, Celennia Memorial Library, Suffering Sacchariferous, Yahse Humus, Pinetorum, Tiny seed,
Sharuru, Waypoint scanner kit, Rigobertine, Purple purgation cloth, Ingrid, Headless Torturer, Popoto, Selbina Butter, Dhalmel
Meat, Olive Oil, Black Pepper, Faerie Apple, Maple Sugar, Cinnamon, Ansegusele, Chomo Jinjahl, Kanil, Malfud, Kopopo, Benaige,
Oscairn, Ergon Locus, Fritha, Pungent Patricia, Glorious Earring, Chelidoine, Risen Hackles, Patient Snake, Celennia Memorial
Library card, Reja Ygridhi, Twelve Orders dossier, Jozhud, Oingo-Zoingo, Chumli-Mojumli, Terwok, Marjoirelle, Grevan, Mastan,
Oka Qhantari, Scouts' Coalition, Pagnelle, Gontrain, Rockberry, Relentless Storm, Jaroney-Baroney, Hades (First Form),
Crystallized psyche, Levil, Pioneers' Coalition, Eamonn, Fomor Pioneer, Reive unity, Emjook-Renook, Nicked dagger, Sepulcher
ensign, Ash runic board, Adoulin's Refuge +1, Arciela's Grace +1, Ygnas's Resolve +1, Estelle, Margret's writ of summons,
Portrait of Melvien, Melvien's turn, Melvien's death?, Margret's memo, Ring of supernal disjunction, Gladiatorial writ of
summons, H-P Bayld, Zaffeld, Velkk Sentinel, Arciela's skirt, Arciela's spare bonnet, Councilor's Cuffs, Councilor's Garb,
Vastran, Fostaig, Lamaron, Irate Destrier, Cunegonde, Ndah Tolohjin, Eastern Adoulin patrol route, Peacekeepers' Coalition,
Broken harpoon, Extravagant harpoon, Inventors' Coalition, Unblemished pioneer's badge, Yeggah Dolashi, Goblin Drink,
Mligni-Vorgut, Barkarole Earring, Snapweed, Snapweed Tendril, Snapweed Secretion, Fernfelling Chapuli, Mantid bait, Truculent
Mantis, Flayed mantid corpse, Qiqirn Hood, Senroh Skewer, Vaulois, Misdelivered parcel, Midrium Ingot, Raaz Leather, Amchuchu's
Missive, Rarab Tail, Midras's explosive sample, Report on Midras's explosive, Tenshodo, Midras, Amchuchu, Raibaht, Packet of
Midras's explosives, Incensed Pineapple, Tarnished ring, Rusty locket, Midras's Helm +1, Cid's Secret, The Usual, Apex Leech,
Memo from Midras, Cid's catalyst, Chunk of milky white minerals, Blank ash runic board, Dread Spikes, Sanguine Blade, Aged
undying Naakual crest, Teodor's blood sigil, Prototype sigil pearl, Waypoint recalibration kit, Dhokmak, Ashrakk, Malignant
Acuex, Hell-spawned Orthrus, Dhokmak's blood sigil, Ashrakk's blood sigil, Fallion, Hot Spring, Apolliane, Marble Nugget,
Pickaxe, Floralie, Tevigogo, Ionis, Bedrock Crag, "Demolishing", Trbl. Pickaxe, Leautiere, Magma survey report, Colonization
Reive, Traiffeaux, Rabbit Hide, Raaz Tusk, Cicatricose Raaz, Serac Rabbit, Cletae, Pair of fuzzy earmuffs, Octavien, Yahse
wildflower petal, Sowilo Claymore, Rune Fencer, Sylvie, Petrified Log, Fistful of homeland soil, Matre Bell, Geomancer, Gaddiux,
Runic kinegraver, Vial of vivid rainbow extract, Insidio, Insidio's extinguished lantern, Runeist Coat, Ignis, Tenebrae, Pflug,
Udip Ferawoh, Spinescent Protuberance, Bullwhip Belt, Restrainment resilience, Mano-Amano, Fistful of numbing soil, Oblor,
Alluring Orobon, Startled Uragnite, Dabnorrin, Vessel of summoning, Yeggha Dolashi, Zurko-Bazurko, Octavernost, Arcus Blades,
Strange Apparatus, Refined Ra'Kaznar fiber, Iridal core of the tomb, Iridal core of the ruins, Iridal core of the pass, Arcus
fiber, Erilaz Surcoat, Codex of Etchings, Numbing Blossom, Nhili Uvolep, Vestavius, Ergon Locus, Silver luopan, Deranged
Ameretat, Filiae Bell, Dowser's Wand, Bayld, Trial Wand, Ifritite, Beorc Sword, Staumarth, Apex Eft, Rune saber, Frost-encrusted
flame gem, Flask of fruiserum, Exudation, Toppled Tree, Large strip of Velkk hide, Pair of Velkk gloves, "Climbing", Chya
Mindorah, Calfcleaving Chapuli, Bothersome Chapuli, Chapuli horn, Choubollet, Dhalmel Leather, Umbril Ooze, Twitherym Scale,
Watercraft, Watercrafting, Veldeth, Velkk Necklace, Velkk Mask, Ohruru, Letter from Octavien, Gelus, Flabra, Tellus, Sulpor,
Unda, Lux, Secrets of Runic Enhancement, Runeist Trousers, Lerene, Ancestral Cloth, Lerene's paten, Pulverizing, Peppe-Aleppe,
Ruszor Hide, Slobbering Ruszor, Algor resilience, Peppe-Aleppe's superlative tonic, Hegnor, Inthius, Rime ice fragment, Nestroh,
Delectable Orobon, Delectable Orobon Steak, Paresis resilience, Fritha, Cunning Craklaw, Vial of toxic Zoldeff water,
Trailblazing Pickaxe, Runje Desaali, High-Purity Bayld, Lexeme Blade I, Epeolatry, Vial of crimson catalyst, Broken rapier hilt,
Numbing blossom seed, Trial Blade, Dimidiation, Geosuke, Bygone Geomancer, H-P Bayld, Rusted handbell, Emblazoned handbell,
Nodal Wand I, Idris, Coalition Ether, Coalition Potion, Orsa-Porsa, Apkallu Egg, Felicifruit, Uleguerand Milk, Hot springs care
package, Calor resilience, Wescolina, Acuex Ore, Putrid Acuex, Flatus Acuex, Geomancy Mitaines, Lhaiso Neftereh's bell, Geomancy
Pants, Rumin-Flumin, Land of Milk and Honey hive, Full Land of Milk and Honey hive, Ndah Tolohjin, Toxin resilience, Helina,
Azimuth Coat, Holla crystal of gales, Dem crystal of dunes, Mea crystal of flames, Pale azure cloth, Treatise on azimuth
clothcraft, Crystallized lifestream essence, Kupon A-AF +3, Fiendish Skin, Siren's Hair, Arachne Thread, Khroma Ore, Star
Sapphire, Climbing, Gurren-Murren, Cupful of dust-laden sap, Inmot-Pinmot, "Watercrafting", Fistful of pristine sand, Jhen
Durheka, Ravine water testing kit, Goblin Grenadier, Map of the Northlands area, pocket mogbomb, Trivia Challenge Kupon,
Gauntlet Challenge Kupon, Festival Souvenir Kupon, Mega Bonanza Kupon, Mirke Wardecors, Nuevo Coselete, Royal Redingote, Atma of
Echoes, Omnis Stone, Squintrox Dryeyes, Beastmen's Seal, Anwig Salade, Champion's Galea, Selenian Cap, Atma of Dread, Angel skin
key, Behemoth key, Blitzer Poleyn, Desultor Tassets, Tatsu. Sitagoromo, Atma of Ambition, Custom Cardian, Orb of Batons, Orb of
Coins, Orb of Cups, Orb of Swords, Peach coral key, Seed Fragment, Seed Afterglow, Destrier Beret, Sprinter's Shoes, Amicitia
Stone, Veritas Stone, Sapientia Stone, Sanctitas Stone, Felicitas Stone, Divitia Stone, Studium Stone, Amoris Stone, Caritas
Stone, Constantia Stone, Spei Stone, Salus Stone, Chocobo key, Orc. Armor Plate, Quadav Backscale, Yagudo Caulk, Andrause, Black
book, Mtl. Beastcoin, Silver Beastcoin, Soul Plate, Soultrapper, Renfred, Bompupu, Gorattz, Cactuar key, Goblin Footprint,
Phalanx, Gustav Tunnel, Dark sap crystal, Bowl of bland Goblin salad, Vegnix Greenthumb, Seedspall Roseum, Jug of greasy Goblin
juice, Chuglix Berrypaws, Seedspall Caerulum, Chunk of smoked Goblin grub, Dribblix Greasemaw, Seedspall Viridis, Adventurer's
Certificate, Seed Mandragora, Amber Key, Sahagin Key, Gimb, Bou the Righteous, Hurr the Betrayer, Seed Crystal, Ebon Key,
Prismatic Key, D. Shantotto, Tonberry key, Map of the Quicksand Caves, Goblin Geologist, Navaratna talisman, Loadstone, Open
Sesame, Nanaa Mihgo, Bopa Greso, Cha Lebagta, Red coral key, Aldo, Lode Golem, Fired Urn, Steely Weapon, Holey Horror, Skeleton
Scuffler, Blest Bones, Luminous blue fragment, Luminous purple fragment, Luminous yellow fragment, Luminous green fragment,
Luminous red fragment, Luminous beige fragment, Gysahl Greens, Chocobo Digging, Tablet of Hexes: Blight, Riko Kupenreich,
Henchman Moogle, Oxblood key, Abd-al-Raziq, Kuroido-Moido, Faulpie, Trodden Snow, Padded Box, Fine Parchment, Enchanted Ink,
Earth Crystal, Seedspall Lux, Seedspall Luna, Seedspall Astrum, Mark of Seed, Azure Key, Ivory Key, Seed Yagudo, Seed Quadav,
Seed Orc, Seed Goblin, Hatchet, Sturdy metal strip, Piece of rugged tree bark, Savory lamb roast, Traverser stone, Ouzelum,
Resplendent roc quill, Sturdy Pyxis, Bennu, Abyssite, Cirein-croin, Glistening orobon liver, Doffed Poroggo hat, Cep-Kamuy,
Heqet, Itzpapalotl, Venomous wamoura feeler, Bulbous crawler cocoon, Distended chigoe abdomen, Lunar abyssite, Joachim,
Briareus, Dented Gigas shield, Warped Gigas armband, Severed Gigas collar, Alberic, Decaying diremite fang, Awahondo, Resheph,
Machine Outfitter (Altepa), Fuel reservoir, Martello, Cracked fuel reservoir, Cruor, Machine Outfitter, Machine Outfitter
(Uleguerand), Ohbiru-Dohbiru (A), Kenapa-Keppa (A), Bucket of compound compost, Rubicund Adenium, Dance Shoes, Stream Amoeban,
Sanguinet, Resistance Credits, Silver Owl (A), Pinch of moist Dangruf sulfur, Azure abyssite of prosperity, Forbidden Key,
Yoran-Oran (A), Rockhopper, Phial of counteragent, Jupiter's Ring, Fluorite Ring, Curilla (A), Vial of lambent potion, Lugarhoo,
Lugarhoo's eyeball, Filthy Gnole Claw, Luison, Scarlet abyssite of furtherance, Garnev, Malachite, Elite Beret, Maahes, Ayame,
Repair Trunk, Rainbow pearl, Chipped wind cluster, Piece of dried ebony lumber, Lambent Scale, Farfadet, Coeurl Mantle, Vat of
martello fuel, Empty fuel vat, Gasponia stamen, Cura II, Boulder Eater, Fat Worm Meat, Hedrov, Sheet of Destiny Destroyer tunes,
Rahal, Trion's directive, Ostalie, Ember-encrusted orichalcum, Elite Royal Collar, Gumbah, Drangord, Drake Fang, Do'Bho
Venomtail, Old Quadav, Brass Quadav, Copper Quadav, Naji's Loop, Chalvatot, Solidago flower, Naji, Domenic, Iapetus, Seafood
Gratin, Missive to Altennia, Altennia, Curilla, Twinned Shield, Mighty Strikes, Invincible, Survival Guide, Reikuu, Nii Aquu,
Gessho, Tengu Shawl, Tengu War Fan, Quemaricond, Orcish battle plan, Quemaricond's report, Manafont, Shami, Elijah, Valaineral R
Davilles, Voucheramme, Hinrich, Dallus-Mallus, Noillurie, Hi-Elixir, Chac-chacs, Loughnashade, Duban, Despairing psyche,
Ghatsad, Gift for Megomak, Cast metal plate, Halvung Staging Point, Gloom Phantom, Magh Bihu, Dazbog, Pure white ampoule,
Tarnotik, Snow Lily, Twinkbrix, Koru-Moru, Spectral Crimson, Spect. Goldenrod, Luminicloth, Sibyl Scarf, Fomor Bard, Fomor
Paladin, Fomor Red Mage, Haunt, Srei Ap, Revenant, Utukku, Wekufe, Qaitu, Sassa-Kotassa, Sheelala, Habida-Jubida, Pellio, Red
Grass Cloth, Yagudo Drink, Dream Flower Petal, Alraune, White Rolanberry, Ripe White Rolanberry, Rolanberry 854, Rolanberry,
Guardian Crawler, Drone Crawler, Matron Crawler, Queen Crawler, Awd Goggie, Maat, Muckvix, Miladi-Nildi, Beastmen's Seal, Mumor,
Cloth-lined basket, Map to the woman's home, Maat's pillow, Acidic Humus, Alkaline Humus, Watermelon, Mandragora Warden,
Scamplix, Gancanagh, Pachypodium, Plat. Mog. Belt, Naja Salaheem, Lock of golden hair, Ziamet Khud, Ziamet Peti, Ziamet
Bazubands, Ziamet Salvars, Ziamet Nails, Incantrix, Aspirant's canteen, Tokkosho, Cornelia's Belt, Suffering psyche, Anguished
psyche, Rancorous psyche, Determined psyche, Raebrimm's memento, Doll Gizmo, Manipulator, Talos, Maat's Mix, Twinned Blade,
Brash Gramk-Droog, Velkk Defiler, Velkk Inquisitor, Liber Daemonium, Oshasha's Treatise, Romaa Mihgo, Dancing Wolf,
Agado-Pugado, Rahi Fohlatti, Loadstone, Altepa Gate, Spelunking Sabotender, Sand Tarantula, Mnejing's receiver, Uran-Mafran,
Remnants Permit, A Stygian Pact, Engraved Tablet, Carmine Swallows' map, Hi-Elixir Tank, Glowing Hearth, Oscarnot, Zemerine,
Gama-Shama, Esthete's Masque, Esthete's Coat, Esthete's Hose, Kupon AW-WK, Mog Kupon AW-WK, Hoptoad, Eastern Ginger, Fly Lure,
Lufaise Fly, Reaper, Gavoroi, Chocobucks, Tosuka-Porika, Kohlo-Lakolo, Piece of evidence, Sublime lucky egg, Oden, Tateeya, No
Strings Attached, Thunder Hammer, Brygid, Ruenda, Nbu Latteh, Azima, Bronze Harness, Scale Cuisses, Scale Greaves, Witch Hat,
Marduk's Jubbah, Marduk's Dastanas, Marduk's Shalwar, Sorcerer's Sabots, Omelette Sandwich, Magicked doll, Per. Lucky Egg,
Stygian Ash, Bronze-hued tag, Silver Knife membership card, Abda-Lurabda, Apkallu Guide, Olduum Ring, Aeropearl, Dkhaaya,
Man-made solution, Repaired aeropearl, Lamian Fang Key, Apkallu Scepter, Hamsi, Wahnid, Skeleton Key, Chainspell, Vial of
Chaos's blood, Jabbos, Oggbi, Rep. Plat. Medal, Silver Knife, Voracious Psyche, Star-crested summons, Strange doll, Malduc,
Rashid, Cleades, Argus, Blue acidity tester, Red acidity tester, Fetich Head, Fetich Torso, Fetich Arms, Fetich Legs, Amber
Quadav, Greater Quadav, Onyx Quadav, Veteran Quadav, Zi'Ghi Boneeater, Ayame, Naji, Faded Crystal, C. L. report, Karst, Letter
to the consuls, Baraka, Helaku, Warchief Vatgit, Melek, Dark key, Black Dragon, Seeker, Kindred crest, Kindred report,
Adventurer's Certificate, Makarim, Lucius, Zeruhn report, Alois, Lizard Egg, Prishe, Abyssite of the cosmos, Primeval Brew, Melo
Melo, Variegated uragnite shell, Amphitrite, Crimson traverser stone, Ivory abyssite of prosperity, Ivory abyssite of destiny,
Zuah Lepahnyu, Iratham, Kutharei, Sippoy, Yaanei, Rani, Raja, Abyssite of discernment, A Moonlight Requite, Glavoid, Luxuriant
manticore mane, Fat-lined cockatrice skin, Sticky gnat wing, Sodden sandworm husk, Blood Weapon, Slowga, Stonega IV, Quake II,
Sedna, Glossy sea monk sucker, Shimmering pugil scale, Iku-Turso, Hrosshvalur, Kukulkan, Tattered hippogryph wing, Cracked wivre
horn, Mucid Ahriman eyeball, Cruor Prospector, High Bear (A), High Bear, Ferdechiond (A), Espionage pearlsack, Diegai (A),
Baladanzo (A), Bog Body, Gpwdr. Swathe, Regine, Rugiette, Plateau Chestnut, Abyssea - Altepa, Manigordo, Manigordo Tusk, Jonette
(A), Torn recipe page, Orison Seal: Legs, Raider's Seal: Legs, Ferine Seal: Legs, Unkai Seal: Legs, Resistance Sapper, Paralysis
trap fluid, Paralysis trap fluid bottle, Resistance Sapper (Misareaux), Resistance Sapper (Attohwa), Weakening trap fluid, Chasm
Gnat, Weakening trap fluid bottle, River Murex, Magicked flaxen sack, Stamina Apple, Azouph Greens, M. Counteragent, Schnitter,
Chocobo Tamer (Misareaux), Chocobo Blinkers, Lord Varney, Gukumatz, Sanguine Spike, Sapphire abyssite of sojourn, Sand Sweeper,
Surveyor, Bonfire, Dune Manticore, Desert Puk, Powder Casket, Brine Crab, Versa Breeches, Fontoumant (A), Dark Fissure, Pasture
Funguar, Smudged letter, Yellow linkpearl, Taru Tot Toyset, Clionid Wing, Veld Clionid, Jade abyssite of prosperity, Tantra
Seal: Head, Creed Seal: Head, Aoidos' Seal: Head, Mavi Seal: Head, Caoineag, Cup of Tahrongi cactus water, Viridian abyssite of
lenity, Naruru, Ranpi-Monpi, Sieglinde Putty, Damaged stewpot, Naruru's stewpot, Orblight, Spuk, Julio, Purple Polypore, Shadow
Funguar, Soothing Potion, The Walking Wounded, Sunbeam fragment, Hi-Reraiser, Miasmal counteragent recipe, Salinator, Distilled
Water, Seashell, Shih Tayuun, Jade abyssite of lenity, Water Crystal, Apururu, Kopuro-Popuro, Woodworker's belt, Viscous
Spittle, Spitting Spider, Crimson abyssite of lenity, Colti (A), Parradamo supply pack, Iron Eater's pearlsack, Rainbow-colored
linkpearl, Scarlet abyssite of kismet, Naji's linkpearl, Soulgauger SGR-1, Gauger Plate, Cleades (A), Turul, Fistule, Bloodeye
Vileberry, Eccentric Eve, Depths Digester, Azure abyssite of merit, Black Mantle, Machine Outfitter (Attohwa), Machine Outfitter
(La Theine), Mesa Wivre, Captain Rashid's linkpearl, Captain Argus's linkpearl, Captain Helga's linkpearl, Seal of the
resistance, Piketo-Puketo (A), Vial of flower-wower fertilizer, Tahrongi tree nut, Aladoverre, Chipped linkshell, Cracked
linkshell, Grimy linkshell, Helter-skelter, Peapuk, Russet Rarab, Aestutaur, Black Earring, Darkness Earring, Helga (A), Naji
(A), Naji's gauger plate, Evolith, Talib (A), Limule Pincer, Bopa Greso (A), Hastily scrawled poster, W. Spider's Web, Hungry
Wolf, Galkan Sausage, Giant Sheep Meat, Rosswald, Mad Sheep, Guild Flyers, Sieglinde, Mineral gauge for dummies, Tube of
alchemical fertilizer, Cuelebre, Adze, Minhocao, Chukwa, Mictlantecuhtli, Bloodied arrow, Crimson bloodstone, Exoroche, Rusty
Kunai, Rusty Spear, Rusty Zaghnal, Rusty Shield, Sentinel Crab, Deraquien (A), Elmemague (A), Pocket supply pack, Standard
supply pack, Hefty supply pack, Pack of molten slag, Letter of receipt, Guimauve, Pavan, Behemoth Ring, Ponono, Red Ghost,
Crevice Amoeban, Amoeban Pseudopod, Joulet (A), Gallijaux (A), Broken Willow Fishing Rod, Willow Fishing Rod, Light Crystal,
Gelzerio, Lusiane, Murex Spicule, Escarp Murex, Apple Pie, Apple Pie +1, Yasuji (A), Medical supply chest, Sapphire abyssite of
merit, Gieremund, Magicked hempen sack, Flame Skimmer, Inugami, Resistance Sapper (Vunkerl), Chocobo Tamer (Vunkerl), Abyssea -
Attohwa, Chapi Galepilai, Morlepiche, Treacle Slug, Peshi Yohnts (A), Hardened Bone, Viridian abyssite of guerdon, Black
Whisker, Slaughterous Smilodon, Crimson abyssite of celerity, Dhea Prandoleh, Mham Lahrih, Signal firecracker, Confederate
Belfry, Wildcat Volunteer, Ghoyu's Reverie, Ruby, Rotih Moalghett, Fort key, Laa Yaku the Austere, Mihgo Mithkabob, Mithran
Bivouac, Poet god's key, Karaha-Baruha, Robel-Akbel, Lehko Habhoka, Zodiac Ring, Bundle of half-inscribed scrolls, Vial of
military prism powder, Excenmille, Kingslayer Doggvdegg, Gherrmoga, Bloodwing Deathrainer, Bloodwing Maimer, Ram Staff, Rholont,
Letter to Count Aurchiat, Geltpix, Length of Jugner ivy, Young Behemoth, Behemoth Horn, Vunkerl herb memo, Vunkerl herb, Carbon
Fish. Rod, Menechme, Darksteel Sheet, Fingerfilcher Dradzad, Angelstone, Orcish infiltration kit, Fangmonger Colossus,
Tombstone, Griffon Ring, Louxiard, Machionage, Illeuse, Sabiliont, Elnonde, Loillie, Plume d'Or, Deathstone, Retrace,
Mainchelite, Miah Riyuh, Windurstian Bulwark, Cobra Staff, Shard of optistone, Shard of aurastone, Shard of orastone, Magicite,
Yagudo Parivir, Giganotaur, Kindred Incantor, Blurry Eye, Protective Ward, Tiny Lycopodium, Diordinne, Number eight shelter key,
Orcish Turret, Fullmetal Bullet, 108-Knot Quipu, Dorter Key, Yagudo Eradicator, Yagudo Knight Templar, Yagudo Prioress, Yagudo
Prelate, Iron Grille, Air Elemental, Daigraffeaux, Orcish warmachine body, Succulent Cactus, Succulent dragon fruit, Sunken
Hollow, Nhev Befrathi, Syu Befrathi, Kitty Rod, Green recommendation letter, Zonpa-Zippa's All-Purpose Putty, Goliath Worm,
Paladin lobster, Scutum crab, Lance fish, Flint Stone, Orcish Bloodletter, Icarus Wing, Randecque, Red recommendation letter,
Charred propeller, Oxidized plate, Piece of shattered lumber, Irradiant strand, Scintillant strand, Refulgent strand, Bottled
Pixie, Yagudo High Priest, Adrasteia, Scholar's Testimony, Hauberliond, Darkfire cinder, Striking Snake, Liquid quicksilver,
Gelid sulfur, Beastbane bullets, Count Furfur, Count Murmur, Tartalo, Stellar Earring, Ronfaure maple syrup, Long-life biscuits,
Flask of Kingdom water, Biscuit a la Rholont, Peiste Skin, Recall-Jugner, Small starfruit, Starfall Hillock, Inky black Yagudo
feather, War Lynx, Star Globe, Blackened Siredon, Forest Carp, Greedie, Pipira, Red Rose, Babubu, Cobraclaw Buchzvotch, Military
scrip, Wyatt, Oruga (A), Frostbloom, Stearc Subligar, Mechanical Menace, Spectator, Abyssea - Uleguerand, Sub-zero Gear,
Snowflake, Verglas Golem, Camelopardalis, Olyphant, Svelldrake, Ergdrake, Adasaurus, Dune Cockatrice, Ectozoon, Gastornis,
Hoarmite, Nannakola, Ermit Imp, Akrab, Benumbed Vodoriga, Fear Dearg, Dominion Notes, Bluffalo, Barrens Treant, Ken, Blank
Gauger Plate, Alisa, Moon pendant, Emerald abyssite of expertise, Alisa (A), Malene (A), Sabulous Clay, Bugul Noz, Puppet's
Blood, Waugyl, Chumimi, Chemioue, Tapoh Lihzeh, Badlands Salt, Badlands Crab, Composite Fishing Rod, Halcyon Rod, Sand Pugil,
Titus, Military ink package, Somn-Paemn, Windurstian Tea Leaves, Oiheaurese (A), Yachemidot (A), Wyvern egg, Wyvern egg shell,
Emerald abyssite of lenity, Gaunab, Ocythoe, Kalasutrax, Voidwatch Officer, Voidwatch alarum, Planar Rift, Gulool Ja Ja,
Gurfurlur the Menacing, Medusa, Battleclad Chariot, Long-Armed Chariot, Long-Bowed Chariot, Armored Chariot, Runic key, Captain
Wildcat badge, Vigil Weapon, Mythic Weapon, Stray Cloud, Glyryvilu, Caliginous Blade, Light Buckler, Rukususu, Pinch of pixie
dust, Zazarg (A), Blanga, Benumbed Eye, Rimed Wing, Chillwing Hwitti, Imp Sentry's Horn, Imperial pearl, Vermillion abyssite of
lenity, Brugaire, Prismatic Elixir, Teekesselchen, Bubbling Oil, Sinister Seidel, Kuoh Rhel, Grauberg Greens, Woozyshroom,
Indigo abyssite of confluence, Dagger of Trials, Baronial Bat, Annals of Truth, New Fei'Yin seal, Burnt seal, Archlich
Taber'quoan, Ancient Sorcerer, Ancient Warrior, Cursed Puppet, Magic Flagon, Ark Pentasphere, Ark Angel MR, Ark Angel TT, Ark
Angel EV, Ark Angel HM, Ark Angel GK, Blank, Monitor Gauger Plate, Stygian Djinn, Abyssea - Grauberg, Faunus Wyvern, Putrid
Peapuk, Glade Wivre, Sensenmann, Deimobugard Gauger Plate, Peak Pugil, Glen Crab, Seelie, Unseelie, Goblin Plunderer, Goblin
Meatgrinder, Sierra Tiger, Old piece of wood, Dervo's Ghost, Gizerl's Ghost, Gordov's Ghost, Detzo, Hishahma, Guilboire, Snoll
reflector, Experiment cheat sheet, Frost Bomb Mk-II, Frosted snoll reflector, Kurou-Morou, Ramblix, Cornelia, Goblin Bread,
Goblin Pie, Goblin Chocolate, Unkai Seal: Hands, Caller's Seal: Hands, Estoqueur's Seal: Hands, Mavi Seal: Hands, Ekhu
Pesshyadha, Zabahf, Hajaom, Tehf Kimasnahya, Vial of luminous water, Bibiki Seashell, Cornelia (A), Pursuer's Wing, Dhorme
Khimaira, Piece of sodden oak lumber, Sodden linen cloth, Dhorme khimaira's mane, Snow God Core, Sisyphus Fragment, High-Quality
Marid Hide, Tyamah, Purere, Latifah, Valderotaux, Polly, Iceberg Murex, Floe Amoeban, Crag Limule, Range Clionid, Vermillion
abyssite of avarice, Goggehn, Porphyrion, Mimas, Delkfutt Key, Delkfutt key, Letter to the ambassador, Zauko, Torch coal,
Baldric, Subniveal mines, Eight of Clubs, Elegant gemstone, Hilda, Letter from Werei, Werei, Sa'Nha Soulsaver, Go'Bha
Slaughterer, Ku'Jhu Graniteskin, Da'Shu Knightslayer, Nafiwaa, Medicine Eagle, Tall Mountain, Eastern Sphinx, Western Sphinx,
Altepa moonpebble, Rondipur, Cannau, Wanzo-Unzozo, Olavia, Pea Soup, Emerald Soup, Glyke, Tunnel Worm, Stone Eater, Carrion
Worm, Tantra Seal: Hands, Sylvan Seal: Hands, Cirque Seal: Hands, Creed Seal: Hands, Ladybug Wing, Ladybug, Michilca (A),
Perfaumand (A), Resilient Mantle, Triarius IV-XIV, Princeps IV-XLV, Centurio IV-VII, Wivre egg, Mokkurkalfi, Reinforced cermet,
Quu Bokye, Vellum, Lynx pelt, Eight of Hearts (A), Eight of Clubs (A), Silver pocket watch, Kororo, Adaman Ore, Frag Rock,
Magma, Salamander, Davyad, Hare Meat, Glocolite, Blind Moby, Smothered Schmidt, Garuda Prime, Wind Protocrystal, Mini Tuning
Fork of Wind, Azdaja, Decaying Molar, Xibalba, Ominous Skull, Indigo abyssite of lenity, Kaggen, Akvan, Pil, White stratum
abyssite III, Shadow fragment, Ambrotien, Endracion, Grilau, Nelcabrit, Letter to the ambassador, Mimas, Porphyrion, Delkfutt
Key, Ding Bats, Orcish Mail Scales, Sneak, Churano-Shurano, Magicked astrolabe, Figure of Titan, Figure of Garuda, Figure of
Leviathan, Suparna, Suparna Fledgling, Honor, Valor, Drops of Amnio, Prince Trion, Royal Knights' Davoi report, Elesca,
Violitte, Invisible, Searcher, Savae E Paleade, Pius, Grohm, Mourices, Mythril Sand, Mine Gravel, Dreamrose, Sabotender
Enamorado, 1000 Needles, Piece of paper, Shadow, Crystal dowser, Prelate Key, Tonberry Stabber, Tonberry Chopper, Tonberry
Slasher, Temple Guardian, Piece of a broken key, Nio-Hum, Nio-A Funguar, Archducal audience permit, Letter to Aldo, Silver bell,
Paya-Sabya, Yagudo torch, Crest of Davoi, Baudin, Coeurl Meat, Magicite: Optistone, Magicite: Orastone, Magicite: Aurastone,
Coruscant rosary, Black matinee necklace, Sattal-Mansal, Quadav Charm, Quadav Augury Shell, Airship Pass, Message to Jeuno (San
d'Oria), Conquest Overseer, Tenshodo Membership, Couchatorage, Marauder Dvogzog, Ancient San d'Orian tablet, Corrupted Soffeil,
Corrupted Yorgos, Corrupted Ulbrig, Ancient San d'Orian book, Arnau, Orcish hut key, Fodderchief Vokdek, Strongarm Zodvad,
Sureshot Snatgat, Darokbok of Clan Reaper, Derakbak of Clan Wolf, Jagidbod of Clan Reaper, Wolf Clan Warmachine, Reaper Clan
Warmachine, Orcish Axe, Orcish Fodder, Crystal Bass, Zantaviat, Lost document, Temple Knights' Davoi report, Galaihaurat,
Ruillont, Deaufrain, Equesobillot, Vicorpasse, Bronze Sword, Rescue training certificate, King Destin, New Fei'Yin seal, Burnt
seal, Archlich Taber'quoan, Ancient Sorcerer, Ancient Warrior, Gigaplasm, Macroplasm, Microplasm, Nanoplasm, Miraclesalt, Shadow
fragment, Shadow of Rage, Poison Potion, Bastokan Flag, Frescheque, Raminey, Equette, Blackbone Frazdiz, Rainbringer Vjatvot,
Rainbringer Yjatvot, Tiny wristlet, Yinyang Lorgnette, Goblin Coif, Goblin Cutting, Choplix's Coif, Goblin Preceptor, Grimoire
Guru Grimogek, Dread Dealing Dredodak, Bugbear Porterman, Buffalo Hide, Sheep Leather, Steel Sheet, Linen Cloth, Artificial
Lens, Moblin Thread, Undead Skin, Goblin recommendation letter, Quelveuiat, Splinterspine Grukjuk, Hooknox, Yagudo Avatar,
Yagudo Headgear, Yagudo Cutting, Vault quipus, Tsoo's Headgear, Velvet Cloth, Rainbow Cloth, Bugard Tusk, Cockatrice Skin, Wool
Thread, Yagudo Feather, Black Pearl, Gusgen Clay, Nereus, Luto Mewrilah, Magian Moogle, Dark Meed, Magian trial log, Wamoura,
Wamoura Prince, Spinner, Etteh Sulaej, Angelica, Trompe L'Oeil, Temple of Uggalepih, Tandem Necklace, Copper Meed, Magian
Mooglehood missive, Adventuring Fellow, Tandem Necklace +1, Silver Meed, Seaboard Vulture, Gold Meed, Kindred's Crest, Chululu,
Tarut:Death, Tarut:The Hermit, Tarut:The King, Tarut:The Fool, Raptorlegs Gedwad, Peshi Yohnts, Retto-Marutto, Teerth, Diamond
Quadav, Bugard Leather, Turtle Shell, Tiger Leather, Lizard Molt, Quadav Parts, Quadav Barbut, Da'Vhu's Barbut, Orcish seeker
bats, Tiger Hide, Bugard Skin, Sheep Wool, Red Grass Thread, Stone Monument, Selbina Clay, Clay Tablet, Loo Kohor, Ram Leather,
Orc Cutting, Orc Helm, Communication from Tzee Xicu, Orcish Overlord, Gadzradd's Helm, Iron Sheet, Linen Thread, Enaremand, Fyi
Chalmwoh, Bullheaded Grosvez, Red oil, Mannequin Pumps, Koblakiq, Demon Pen, Blood Demon, Demon General, Marquis Andrealphus,
Demon Banneret, Demon Secretary, Zeelozok's earplug, Goblin Grenade, Dark Spark, Degenhard, Nomad Moogle, Atori-Tutori,
Seasoning Stone, Fossilized Fang, Fossilized Bone, Olde Rarab Tail, Soul gem, Soul gem clasp, Limit breaker, Shemo, Merit
Points, Buffalostalker Dodzbraz, Cluster Core, Vuntar, Gekko, Champalpieu, Rolanberry 881, Rolanberry 874, Rolanberry 864,
Ajahkeem, Qu'Bia Arena, Reinberta, Mevreauche, Arcane Phantasm, Giant Scale, Ornamented scroll, Minstrel's Dagger, Firedrake,
Flamedrake, Romeo, Wastebasket, Onion Sword, Onion Dagger, Onion Knife, Onion Rod, Onion Staff, Sunsand, Dangruf Stone, Siren's
Tear, Magicked Skull, Ghoul, Bloody Robe, Bogy, Damselfly Worm, Damselfly, Crab Apron, Snipper, Dhalmel Saliva, Bull Dhalmel,
Wild Rabbit Tail, Mighty Rarab, Orcish Axe, Orcish Fodder, Orcish Grunt, Isacio, The Old Lady, Despachiaire, Rouva, Para,
Antique amulet, Cathedral medallion, Elegant Ribbon, Magriffon, Rafflesia Nectar, Treasure map, Rancor Torch, Tonberry
Maledictor, Tonberry Jinxer, Tonberry Imprecator, Unlit Lantern, Rancor Flame, Paintbrush of souls, Valgeir, Scream Fungus, Land
Crab Meat, Land crab bisque, Land Crab, Tableware Set, Gugru Tuna, Katsunaga, Ferchinne, Mistmelt, Ouryu, Daa Bola the Seer,
Ge'Fhu Yagudoeye, Arnica Root, Nickel Quadav, Magnes Quadav, Sabotender, Cactuar, Echo Drops, Cursna, Glittering fragment,
Jaguar Mantle, Mapitoto, Syrillia, Rusese, Map of the Jeuno area, Chocobo license, Raptor companion, Trainer's whistle, Bronze
Bed, Power Bow, Beetle Ring, Beetle Jaw, Isakoth, Aurum Coffer, Epinolle, Book Browser Bokabraq, Chemical Cook Chemachiq, Spell
Spitter Spilospok, Hari Pakhroib, Wild Pamamas, Young Opo-opo, Rycharde, Aragoneu pizza, Felisa, Map of the Toraimarai Canal,
Tressia, Mengrenaux, Fouagine, Noam, Zadant, Ondieulix, Shaded Cruse, Gramary Cape, Yurim, Meret, Blabbivix, Numa, Charging
Chocobo, Raghd, Silver Obi, Gorget, Silver Earring, Red Chip, Yellow Chip, Blue Chip, Green Chip, Clear Chip, Purple Chip, White
Chip, Black Chip, Relaxing Earring, Sanative Earring, Phuabo Organ, Xzomit Organ, Aern Organ, Hpemde Organ, Luminian Tissue,
Yovra Organ, Euvhi Organ, Ul'yovra, Om'yovra, Zaldon, Gabwaleid, Giant Catfish, Dark Bass, Ogre Eel, Zafmlug Bass, Ramona,
Cheupirudaux, Mannequin Head, Mannequin Body, Mannequin Hands, Mannequin Legs, Mannequin Feet, Ye Olde Mannequin Catalogue,
Mannequin joint diagrams, Shooting Fish, Crustacean Conundrum, Charming Trio, Uninvited Guests, Alsha, Mire incense, Better
Humes and Mannequins, Heart of the bushin, Rauteinot, Mulaujeant, Ivory Lizard, Elshimo Marble, Rauteinot's parcel, Sublime
statue of the Goddess, Orcish Footsoldier, Soiled Letter, Anguenet, Lourdaude, Muddy Siredon, Phanauet Channel, Barge ticket,
Barge multi-ticket, Suspicious Hume, Suspicious Galka, Suspicious Elvaan, Suspicious Tarutaru, Bog Bunny, Lizard Tail, Two-Leaf
Mandragora Bud, Noble's Bed, Raptor Mantle, Wool Hat, Kueh Igunahmori, Chetak, Orez-Ebrez, Raptor Skin, Grass Thread, Kindred's
Seal, Greeter Moogle, Merit Point, Shattering Stars, Melyon, La Theine Cabbage, Millioncorn, Boyahda Moss, Oggodett, Steppe
Hare, Sand Hare, Goobbue, Orlando, Goblin Digger, Beastcoin, Chicken Bone, Goblin Cup, Goblin Die, Fingernail Sack, Fish Bones,
Teeth Sack, Rotten Meat, Brutus, Nivorajean, Gazer, Mummy, Map of the Sacrarium, Gatih Mijurabi, Mithran Stone, Parelbriaux,
Baumesel, Powerful Rope, Diederik, Umberto, Bal Shell, Opalescent stone, Yagudo Muralist, Signal Pearl, Tactics Pearl, Old
woman's portrait, Rolandienne, Fhelm Jobeizat, Memorandoll, Meat Jerky, Keshab-Menjab, Lancet Jagil, Tswe Panipahr, Manaclipper,
Manaclipper ticket, Minnow, Shikaree X, Shikaree Y, Shikaree Z, Letter from Shikaree Y, Yafafa, Jonette, Tavnazian cookbook,
Stegotaur, Taurus, Bronze Key, Thief's Tools, Miratete's Mem., Orcish Mesmerizer, Orcish Stonechucker, Teleport-Vahzl, Seeing
Blood-red, Shikaree X's Rabbit, Boneyard Gully, Letter from Shikaree X, Devean, Power Sandals, Mhauran couscous, Baked Popoto,
Tea Set, Tomasa, Travonce, Asrai, Abhac, Vu-Murt, Petrocrab, Cetic Parasite, Ferrocrab, Nakki, Dragon Chronicles, Sinking
Minnow, Travonce's escort award, Anteurephiaux, Leporaitceau, Bloody Coffin, Whispering conch, Memento Muffler, Crawler Egg,
Soldier Crawler, Soun Abralah, Ash Dragon, Ice Cluster, Firebloom Tree wood, Northern vine, Eastern vine, Western vine, Southern
vine, Oswald, Danceshroom, Bagnobrok, Blandine, Celestina, Shrieker, Killer Mushroom, Sleep Dagger, Bluffnix, Goblin Stew 880,
Peiste Leather, Molybdenum Ingot, Griffon Leather, Foulard, Angel Skin Orb, Lootblox, Iron Ore, Molybdenum Ore, M. Silverpiece,
Silver Chain, Angel Skin, Moogle, Mahogany Bed, Selbina Milk, Rock Salt, Vera, Lulupp, Kukupp, Mumupp, Roropp, Popopp, Bubupp,
Tatapp, Kakapp, Lalapp, Nenepp, Broken Mithran Fishing Rod, Mithran Fishing Rod, Workbench, Ten of Coins, Sands of Silence,
Wandering Bulb, Giant Fish Bones, Blackened Toad, Wyvern Skull, Ancient Salt, Lucky Egg, Demon Magistrate, Demon Chancellor,
Tonberry Stalker, Brook Sahagin, Hurricane Wyvern, Sand Digger, Knight Crawler, Trainee Axe, Opo-opo Crown, Glass Fiber F. Rod,
Mep Nhapopoluko, Shall Shell, Quadav Charm, De'Vyu Headhunter, Thunder Hawk, Trader's sack, Zexu, Sand Charm, Crossbones, Map of
Bostaunieux Oubliette, Ripapa, Ramuh Prime, Lightning Protocrystal, Tuning fork of lightning, Whisper of storms, Lacia,
Carbuncle, Grape Daifuku, Dawn Mulsum, Mini Tuning Fork, Mini Tuning Fork of Lightning, Astral Flow, Judgment Bolt, Yaya,
Jimaida, Fat Greedie, Etched ring, Amber Earring, Sardine Ball, Lugworm, Puffball, Elysia, Pradiulot, Alabaster hairpin,
Justinius, Yellow Liquid, Ignidrake, Monarch Linn Patrol Permit, Zalsuhm, Sorrowful Sage, Dancing Dagger, Ghanraam, Runic Seal,
Mordant Rime, Double Axe, Primal Rend, Rytaal, Assault armband, Mage's Staff, Vidohunir, Wightslayer, Expiacion, Runic Portal,
Quicksilver, Leaden Salute, Runic disc, Main Gauche, Pyrrhic Kleos, Death Sickle, Insurgency, Radiant Lance, Assault Armband,
Runic Disc, Drakesbane, Burning Fists, Ascetic's Fury, Sasuke Katana, Blade: Kamu, Nyzul Isle Assault orders, Brave Blade,
Inferno Claws, Stringing Pummel, Killer Bow, Trueflight, Vorpal Sword, Death Blossom, Windslicer, Elder Staff, Scepter Staff,
Garland of Bliss, Swordbreaker, Mandalic Stab, Sturdy Axe, King's Justice, Werebuster, Mystic Boon, Owain, Bismarck, Hyacinth
stratum abyssite II, Planar Rift, Voidstone, Voidwatch Officer, Atmacite Refiner, Abununnu, Fjalar, Hyacinth stratum abyssite,
Isarukitsck, Tsui-Goab, Ig-Alima, Voidwatch alarum, White stratum abyssite VI, A New Menace, No Rest for the Weary, Botulus Rex,
Bulwark Gate, Fool's Drink, Meteor, Carbuncle Prime, Full Moon Fountain, Carbuncle's Pole, Beehive Chip, Odeya, Tavnazian Liver,
Tavnazian Sheep, Fomor, Mythril Meed, Ro'Maeve, Mhebi Juhbily, Vah Keshura, Chef Nonberry, Sandfish, Tonberry Board, Tonberry
Pursuer, Tonberry Shadower, Tonberry Trailer, Pakh Jatalfih, Star Sibyl, Porphyrion, Mimas, Delkfutt Key, Delkfutt key,
Mokyokyo, Zokima-Rokima, Janshura-Rashura, Rakoh Buuma, Letter to the ambassador, Moreno-Toeno, Aurastery, "Creature Counter"
magic doll, Hakkuru-Rinkuru, Southwestern star charm, Portal charm, Three Mage Gate, Jack of Batons, Jack of Coins, Jack of
Cups, Jack of Swords, Lapis monocle, Lapis coral, Hideout key, Windurst Trust permit, Lure of the Wildcat, Tenshodo Invite,
Ghebi Damomohe, Paya-Sabya, Coeurl Meat, Baudin, Sattal-Mansal, De'Vyu Headhunter, Go'Bhu Gascon, Quadav Charm, Archlich
Taber'quoan, Ancient Sorcerer, Ancient Warrior, New Fei'Yin seal, Burnt seal, Pore-Ohre, Quh Berhuja, Southeastern star charm,
Ambrotien, Grilau, Endracion, Arnau, Prince Trion, Death Clan Destroyer, Yukvok of Clan Death, Warlord Rojgnoj, San d'Orian
Flag, Sama Gohjima, Cracked Mana Orb, Leepe-Hoppe, Laa Mozi, Ghoo Pakya, Food offering, Drink offering, Rhinostery, Map of
Giddeus, Star crested summons, Shadow fragment, Heruze-Moruze, Kasaroro, Patt-Pott, Pius, Grohm, Dark Dragon, Starway Stairway
bauble, Rhy Epocan, Ajido-Marujido, Zubaba, Charm of light, Rusty Dagger, Toraimarai Turmoil, Slab of Elshimo Marble, Slice of
Land Crab Meat, Stick of Selbina Butter, Gudav, Dog Collar, Black Wolf, Map of the Gusgen Mines, Salaheem's Sentinels, Mokyokyo,
Zokima-Rokima, Janshura-Rashura, Rakoh Buuma, Leepe-Hoppe, Kerutoto, Bonze Marberry, Cursed Key, Book of the Gods, Rukususu,
Vanono, Talib, Parraggoh, Zinc Ore, Palborough Mines logs, Bronze Knife, Teerth, Celestina, Horatius, Dangruf Stone, Raillefal's
letter, Guilerme, Star Sibyl, Goobbue Humus, Goobbue Gardener, Old Goobbue, Letter from Zonpa-Zippa, Imperial Bronze Piece,
Glory Crown, Mythril mirror, Luminian dagger, Powhatan, Steel Bones, Maul, Replica Maul, Targe, Letter from Domien, Garnet
Quadav, Amulya, Vicious Eye, Brigandine, Homam Corazza, Nashira Manteel, Elki, Bouquet for the pioneers, Sitabaki, Supplies
package, Staging Points, Nareema, Nahshib, Daswil, Waudeen, Meyaada, Runic Portal, PSC Wildcat Badge, Imperial Standing, Mog
Locker, Balrahn's Ring, Ulthalam's Ring, Jalzahn's Ring, Imperial Standard, Cacaroon, The Road to Aht Urhgan, Rodin-Comidin,
Nyzul Isle route, Jazaraat, Ephramadian gold coin, Vial of spectral scent, Rishfee, Ancient Verse of Ro'Maeve, Ancient Verse of
Altepa, Ancient Verse of Uggalepih, Uggalepih Key, Tonberry Cutter, Ajido-Marujido, Windurstian Flag, Atma of the Full Moon,
Raubahn, Razfahd, Ronan, Shell Bug, Monk's Headgear, Amnaf, Imperial Gear, Soulflayer, Rytaal, Fubruhn, Assault, Arrapago Ring,
Imperial Silver Piece, Periqia Assault area entry permit, Lancelord Gaheel Ja, Pyopyoroon, Jody's Acid, Ameretat, Great
Ameretat, Holy One's invitation, Balga champion certificate, Nuu Kofu the Gentle, Chaa Paqa the Profound, Buu Xolo the
Bloodfaced, Juu Zeni the Poisonmist, Judgment Key, Yagudo Flagellant, Brass Statue, Kaa Toru the Just, Holy One's oath, Ashura
Necklace, Dvucca Isle Staging Point, K23H1-LAMIA, Khimaira 13, Allied Council Summons, Percipient eye, Ashu Talif Crew, Ashu
Talif Captain, Malene, Gwill, Steam Clock, Bubbly Bernie, Quus, Babenn, Old toolbox, Small Sword, Manustery ring, Rhinostery
ring, Sedal-Godjal, Aurastery ring, Optistery ring, Orastery ring, Queen of Coins, Queen of Swords, Glove of perpetual twilight,
Three Mage Gate, Corann, Quadav Backplate, Amethyst Quadav, Bronze Subligar, Wahid, Siren's Tear, Otto, Carmelo, Blank Book of
the Gods, Rhinostery certificate, Hinge Oil, Astral compass, Bhaflau Remnants, Kamih Mapokhalam, Pherimociel, Moreno-Toeno,
Dirtyhanded Gochakzuk, Curse Wand, "Star Seeker", Magic-drained "Star Seeker", Bartolomeo, Shell Shield, Young Quadav, Spatha,
Isakoth, Raillefal's note, Imp Wing, Ailbeche, Dreadbug, Giant Shell Bug, Odontotyrannus, Knight's boots, Clothespole, Gallant
Leggings, Ilumida, Rouliette, Battering Ram, Lanolin, Holy candle, Flower Necklace, Nevela, Wobke, Warding Oil, Emerald Quadav,
Badshah, Silver Comet's collar, Collet, Gold Orcmask, Clock tower oil, Orcish Trooper, Engineer's Gloves, Miaux, Decurio I-III,
Altepa polishing stone, Peregrine, Off offering, Eddy, Dropped item, Airship pass, Derrick, Grin, Pygmalion, Honorio,
Baren-Moren, Axe Beak, Hat in Hand, Aquillina, Laila, Dancer's Testimony, Five of Spades, Spare One, Portaure, Haubijoux, Yin
Pocanakhu, Brugaire goods, Balasiel, Cahaurme, Baunise, Coderiant, Deraquien, Book of Tasks, Book of the East, Book of the West,
Knight's soul, Orcish Farkiller, Kite Shield, Paladin, Davoi, Valah Molkot, Amaryllis, Mertaire, Song Runes, Poetic Parchment,
Pikini-Mikini, Greyson, Osker, Mahogany Lumber, Mahogany Log, Tamer's whistle, Sturm, Taifun, Trombe, Beast Trousers, Leather
Vest, Robe, Tunic, Kenpogi, Ancient Blood, Ryan, Guruna-Maguruna, Offa, Offa [S], Withered Berry, Helbort, Alexius, Elm Staff,
Virnage, Rakorok, Bugallug, Dawn talisman, Migliorozz, Phoenix pearl, Phoenix armlet, Gargoyle Iota, Gargoyle Kappa, Gargoyle
Lambda, Gargoyle Mu, Blue bracelet, Green bracelet, Diremite Assaulter, Pso'Xja, Glenne, Aaveleon, Ointment, Ointment Case,
Hariga-Origa, Zoreen, Palguevion, Jelly, Revival Tree Root, Jnun, Doom Warlock, Fly Agaric, Stalactite dew, Squire certificate,
Antreneau, Grilled Hare, Wild Rabbit, Forest Hare, Zvahl Chest Key, Onzozo Chest Key, Grotto Chest Key, Narvecaint, Phillone,
Giollemitte B Feroun, Skeleton Esquire, Medieval Collar, Shamarhaan, Puppetmaster's Testimony, Troll Surveillant, Troll
Engraver, Valkeng, Gantineux, Eperdur, Spirit incense, Gantineux's letter, Teleport-Mea, Vilatroire, Horn Ring, Paytah, Ripped
Cap, Sailor's Cap, Dhalmel Hide, Dhalmel Mantle, Leather Ring, Wild Dhalmel, Marin, Ken's escort award, Sueleen, Kam'lanaut,
Eald'narche, Ethereal Earring, Hollow Earring, Magnetic Earring, Static Earring, Sniggnix, Climbpix Highrise, Gambilox
Wanderling, Grapnel, Gausebit Grass, Regal Die, Rogue's Bonnet, Lebondur, Wadi Hare, Atelloune, Trainee Gloves, Boreal Tiger,
Boreal Coeurl, Boreal Hound, Round frigicite, Square frigicite, Triangular frigicite, Yallery Brown, Pick of Trials, Weapon
training guide, Map to the Annals of Truth, Kaede, Kagetora, Ensetsu, Ryoma, Korroloka Leech, Thread Leech, Strangely shaped
coral, Sealed dagger, Ninja, Khoto Rokkorah, Tree Saplings, Salim, Folzen, Darha, Helmut, Ferghus, Dark Clouds, Militant Gale,
Pensive Beast, Hi-Potion, Hi-Ether, Key Ring Belt, Hermes Quencher, Costume kit, Corrupted dirt, Chakram, Vola, Nidhogg, King
Behemoth, Aspidochelone, Wyrm Beard, Behemoth Tongue, Adamantoise Egg, Brown Belt, Black Belt, Sweet Tea, Savory Shank, Red
Pondweed, Themis Orb, Early Bird Catches the Wyrm, Horns of War, The Hills Are Alive, Maat's Cap, Teyrnon, Yazan, Sand Bat Fang,
Sand Bats, Black Tiger Hide, Forest Tiger, Sabertooth Tiger, Tiger Stole, Dauperiat, Suspicious envelope, Castle Floor Plans,
Orcish Serjeant, Chaosbringer, Dark Knight, Deathbringer, Letter from Zeid, Topaz Quadav, Quadav Mage Blood, Gerwitz's Scythe,
Scythe Victim, Chaos Burgeonet, Burnite Shell, Ichorous Ire, Tokaka, Glimmering mica, Mistroot, Lunascent log, Metallic Slime,
Vitrallum, Pole of Trials, Cailleach Bheur, Retribution, Ifrit's Cauldron, Roberta, Lich C Magnus, Lilith's Rod, Purple Ribbon,
Blue Ribbon, Guslam, Deadly Minnow, Grotto Coffer Key, Bog Sahagin, Marsh Sahagin, Swamp Sahagin, Rock Crab, Blubber Eyes,
Razorjaw Pugil, Old gauntlets, Shadow flames, Evoker's Bracers, Class Reunion, Borghertz, Garlaige Coffer Key, Hunter's Bracers,
Hunter's Braccae, Hunter's Jerkin, Perih Vashai, Fire and Brimstone, Hellmine, Fallen Mage, Fallen Major, Mimic, Boyahda Coffer
Key, Robber Crab, Moss Eater, Drachen Finger Gauntlets, Drachen Mail, Drachen Greaves, Zvahl Coffer Key, Choral Cuffs, Ahriman,
The Requiem, Beadeaux Coffer Key, Myochin Kote, Dire Bat, Volcano Wasp, Ninja Tekko, Eldieme Coffer Key, Spriggan, Tomb Mage,
Tomb Warrior, Chaos Gauntlets, Chaos Cuirass, Chaos Flanchard, Davoi Coffer Key, As Thick as Thieves, Orcish Champion, Boytz,
Gallant Gauntlets, A Boy's Dream, Nest Coffer Key, The First Meeting, Helm Beetle, Crawler Hunter, Temple Gloves, Enveloped in
Darkness, The Crimson Trial, Warlock's Gloves, Eld. Coffer Key, Digaga, Fighter's Mufflers, Fighter's Cuisses, Fighter's Mask,
Beast Gloves, Beast Helm, Beast Jackcoat, Scattered Into Shadow, Gloves, Foss, Rusty Bucket, Kahah Hobichai, Cursed Weapon,
Bruised Starfruit, Lanolin Cube, Wind Pendulum, Lightning Gremlin, Thunder Gremlin, Ogmios, Daze-breaker charm, Evoker's Horn,
Cloister of Storms, Cloister of Gales, Lost Soul, Eight of Cups, Deathmaw Orobon, Devouring Mosquito, Wonder Wands, Muhoho,
Chamama, Illusory Pot, Signal pearl, Jar of reversion dust, Ceraulian, Ardea, Esca, Sturmtiger, Gold Hairpin, Gold Ingot, Shiny
earring, Ranchuriome's legacy, Drachen Brais, Rock Racketeer, The Eldieme Necropolis, Furakku-Norakku, Hae Jakkya, Hae Jakhya,
Karl, White Rock, Visala, Wonder Magic Set, The Wonder Magic Set, Panta-Putta, Meat Maggot, Carmine Chip, Gray Chip, Cyan Chip,
CCB Polymer, Snow Lizard, Frost Lizard, Diremite, Diremite Stalker, Diremite Dominator, Treasure Chest (Monster), Archaic Chest,
Papaka Grass, Desert Dhalmel, Serpopard Ishtar, Chocobo Egg, Hantileon, Crane Fly, Unfinished letter, Ram Mantle, Astragalos,
Fuepepe, Gulmama, Ice Pendulum, Dryad, Evoker's Spats, Carbuncle's Tear, Harmodios, Rhea Myuliah, Wyatt's proposal, Dancer's
Casaque, Maysoon, Super soup pot, Royal Jelly, Death Jacket, Illu Bohjaa, Crawler Calculus, Crawler, Kuzah Hpirohpon, Meriri,
Coeurl, Honoi-Gomoi, Bouncer Club, Star Spinel, Star Necklace, Torino-Samarino, Shantotto's new spell, Shantotto's ex-spell,
Blood and Glory, Olaf, Bone Chip, Bomb Ash, Brass Rod, Hiwon-Biwon, Bomb Arm, Shrapnel, Nogga, Hiwon's Hair, Making Headlines,
Misery Staff, Mighty Fist, Letter from the Darksteel Forge, Cochal-Monchal, Yagudo Cherry, Ahyeekih, Fiva, Vaa Huja the Erudite,
"Darksteel Formula", Raven Scythe, Darksteel Ingot, Gerwitz's Axe, Gerwitz's Sword, Gerwitz's Soul, Chaos Sollerets, Femitte,
Michea, Mythril Ingot, Mythril Ore, White Cape, Black Mud, Brass Canteen, Drachenfall Water, Taillegeas, Albinie, Denvihr, Uli
Pehkowa, Akamafula, Rhimonne, Pyropox, Goblin Pathfinder, Yagudo Herald, Yagudo Interrogator, Sauromugue Skink, Ochu,
Counterfeit Gil, Goblin Doll, Chocobo Bedding, Kaiserin Cosme., My First Magic Kit, Eastern Paper, Shuriken, Tonosama R.Ball,
Dart, Kongou Inaho, Snoll Gelato, Fernan's Diaries, Naphille Pochette, Sphene Earring, Turquoise Ring, Orn, Norejaie,
Rojaireaut, Necroplasm, Indigested stalagmite, Hognosed Bat, Raifa, Degga, Pudding, Indigested ore, Lumomo, Ahko Mhalijikhari,
Wyrmfly, Indigested meat, Harith, Promyvion, Deviator, Provoker, Wailer, Cerebrator, Satiator, Coveter, Satiator Remnant,
Coveter Remnant, Hysteroanima, Psychoanima, Terroanima, Hamayumi, Stone Gorget, Dia Wand, Pagisalis, Nest Chest Key, Treasure
Chest, Completion certificate, Trilok, Dehn Harzhapan, Garlaige Citadel, Pouch of weighted stones, Aurege, Varchet, Romualdo,
Plb. Chest Key, Diary of Mukunda, Fukuro, Scimitar Scorpion, Pavvke, Silver Name Tag, Silver Ingot, Kurando, Silk Caterpillar,
Silkworm Egg, Black Neckerchief, Secodiand, Bat Wing, Koh Lenbalalako, Old Earring, Hunter's Beret, Scavenge, Nue, Nue Fang,
Deadly Dodo, Dodo Skin, Morbolger, Morbolger Vine, Tundra Tiger, Tabar Beak, Eye of the Tiger, Moa Constrictors, Contaminated
Colosseum, Castor's Ring, Pollux's Ring, Ojha Rhawash, Magicmart Flyer, Answald, Miene, Prietta, Auvare, Guilberdrier, Villion,
Capiria, Boncort, Coullene, Leuveret, Blendare, Maugie, Adaunel, Rosel, Taajiji, Hard-boiled Egg, Pamtam Kelp, Tortilla,
Windurstian Tea, Dried Marjoram, Waking Dreams, Say It with Flowers, Diabolos, Ramua, Logging Point, Arrowwood Log, Ash Log, Yew
Log, Willow Log, Walnut Log, Timber survey checklist, Qiji, Romilda, Brass Hairpin, Brass Ingot, Stolas, Bow of Trials,
Prospector's pan, Corked ampoule, Riverbed, Ampoule of gold dust, Trainee Sword, Olbergieut, Faurbellant, Scripture of Wind,
Scripture of Water, Cotton Cape, Wandering Ghost, Miner's Pendant, Beat Cesti, Asuran Fists, Bheem, Namorodo, Ipupu, Salimah,
Sleepshroom, Treant Bulb, Wild Onion, Andecia, Well Water, Tomb Waterskin, Tami, Tami's note, Zelman, Griselda, Rabbit Mantle,
Kuu Mohzolhi, Marguerite, Bondada, Clais, Kyume-Romeh, Pechiru-Mashiru, Machitata, Windshear Hat, New model hat, Seal of
banishing, Teleport-Holla (Scroll), Ropunono, Wight, Rusty Key, Ahriman Lens, Shelling Piece, Bat Eye, Evil Eye, Doom Scorpion,
Derfland Humus, Yatniel, Hagain, Chandelier, Chandelier Coal, Quake Grenade, Cat Burglar's note, Bomb incense, Goblin Box,
Rogue's Poulaines, Omer, Kraken, Egret Fishing Rod, Molybdenum box, Orna, Fomorian Spear, Hyper altimeter, Carbuncle's Ruby,
Poison Leech, Acrophies, Smooth Stone, Matata, Marsh Funguar, Jugner Funguar, Explosure, Exoray, Lich, Bomb Coal, Exoray Mold,
Ancient Papyrus, Odasel, Matoaka, Chameleon Diamond, Gigas Fighter, Sword of Trials, Maharaja, Ground Strike, Pichichi, Saruta
Cotton, Fake moustache, Heko Obi, Shell Ring, Rompaulion S Citalle, Cleuvarion M Resoaix, Drachen Armet, Goblin Thug, Old ring,
Stardust pebble, Wolf Hide, Scentless Armlets, Blood Soul, Marchosias, Hell Hound, Tomb Wolf, Paku-Nakku, Mashuu-Ajuu,
Maabu-Sonbu, Blazing Peppers, Remedy, Hypno Staff, Hanaa Punaa, Lizard Skin, Lizard Gloves, Carrier pigeon letter, Carmelo's
song sheet, Lamia Harp, The Stars of Ifrit, The Siren's Tear, A Test of True Love, "Chanson de Liberte", Siren Flute, Nogelle,
River Crab, Lufet Salt, Knightwell, Amutiyaal, Daggao, Authere, Giaunne, Maloquedil, Anilla, Phairupegiont, Perfaumand,
Perdiouvilet, Pomilla, Cherlodeau, Parcarin, Red Sentinel badge, Red invitation card, Alib-Mufalib, Blue Sentinel badge, Blue
invitation card, Patient Wheel, Paujean, Tilian, Invincible Shield, Manilam, Kaela, Arawn, Pavel, Goraow, Echo Hawk, Deidogg,
Vaghron, Ajithaam, Albiona, Crooked Arrow, Adolie, Yavoraile, Sibila-Mobla, Shiroro, Renik, Hinda, Sutarara, Saprut, Gurdern,
Sagheera, Rinzei, White Sentinel badge, White invitation card, Ibwam, Soni-Muni, Cayu Pensharhumi, Etsa Rhuyuli, Umumu, Yoriri,
Moan-Maon, Chomomo, Naih Arihmepp, Npopo, Lago-Charago, Amagusa-Chigurusa, Funpo-Shipo, Yujuju, Choyi Totlihpa, Kunchichi,
Yaman-Hachuman, Three of Clubs, Green Sentinel badge, Green invitation card, Animal Glue, Garlaige Key, Fallen Evacuee, Mashira,
Broken wand, Naiko-Paneiko, Inner Horutoto Ruins, Windurst Waters scoop, Windurst Walls scoop, Windurst Woods scoop, Port
Windurst scoop, Test Answers, Wendigo, Yoran-Oran, Tattered test sheet, Scroll of Aspir, Cornette, Four-Leaf Mandragora Bud,
Three-Leaf Mandragora Bud, Yuhtunga Sulfur, Snobby Letter, Mandragora, Sylvestre, Mourioche, Yuhtunga Mandragora, Unlucky Rat,
Oil Slick, Narcheral, Marchelute, Tavnazia Pass, Blessed Hammer, Spear of Trials, Water Leaper, Ornamented Door, Norg Shell,
Impulse Drive, Yagudo Necklace, Gerbaum, Zeruhn Soot, Mouse Bat, Vassago, Blessed Radiance, Carrion Dragon, Ratoto, Raimbroy,
Qulun Dome, Beadeaux, Regaining Trust, Clash of the Comrades, Copper Ring, Carmelide, Copper Ingot, Roh Latteh, Letter from Roh
Latteh, Horn Hairpin, Ram Horn, Garnet Ring, Radeivepart, Flame Degen, Napalm, Degen, Cold Bone, Warm Egg, Doom Soldier,
Anemone, Thesis on alchemy, Lokpix, Girtablulu, Sapara of Trials, Chipmy-Popmy, Peerifool, Deed to Purgonorgo Isle, Blank
Target, Eldhrimnir, Club of Trials, Black Halo, Ravorara, Brakobrik, Ancient Bomb, Hoary Bomb Ash, Dusty tome, Pointed jug,
Cracked club, Peeling hairpin, Old nametag, Fallen Comrades, The Medicine Woman, To Cure a Cough, Moblin Hotrok, Moblin Ashman,
Moblin Gurneyman, Moblin Groundman, Jormungand, A Taste for Meat, Tros, Mertaire's bracelet, Waters of Oblivion, Paper Knife,
Evi, Rafaela, Tattered mission orders, Scale Mail, Khumo Daramasteh, Bison Steak, San d'Orian Tea, Icecap Rolanberry, White
Bread, Whitefish Stew, Windurst Salad, Yoskolo, Shilah, Optistery, Bki Tbujhja, Remi Shell, Chocobilious, Sharzalion, Miser
Murphy, Antique Coin, Guardian Statue, Nail Puller, Warlock's Chapeau, Dark Stalker, Altedour I Tavnazia, Tavnazia Bell,
Tavnazian Mask, Healer's Bliaut, Yagudo Abbot, Yagudo Holy Water, Moccasins, Zona Shodhun, Yellow Rock, Herb Seeds, Deathball,
Sobbing Fungus, Soupox, Stationery Set, Laityn, Bag of Seeds, Whine Cellar Key, Fire Elemental, Water Elemental, Demon
Commander, Appollonia, Wizard's Sabots, Ingaevon, Picture Perfect, Twilotak, Misareaux Garlic, Ahriman Tears, Bowyer Ring,
Moblin Wisewoman, Moblin Clergyman, Raminel, Sobane, Taurette, Sheridan, Fontoumant, Brifalien, Koko Lihzeh, Shanruru,
Boizo-Naizo, Sola Jaab, Mathilde, Vobo, Bihoro-Guhoro, Jikka-Abukka, Dalzakk, Smiling stone, Scowling stone, Somber stone,
Spirited stone, Mythril Sallet, Wolf Gorget, Varun, Sharp Stone, Sharp gray stone, Receipt for the prince, Magic trash, Chain
Choker, Mailloquetat, Neraf-Najiruf, Ducal Guard's lantern (unlit), Holy Mace, Beast Whistle, Shalott, Pitantimand,
Teigero-Bangero, Constance, Souren, Zuber, Tower Petition, A Clock Most Delicate, Deal with Tenshodo, Moari-Kaaori,
Ohbiru-Dohbiru, Tahrongi Cactus, Iron Sword, Tebhi, Dabotz's Ghost, Oztroja Chest Key, Beast Collar, Beast Gaiters, Aquaflora,
Yagudo Zealot, Yagudo Conquistador, Yagudo Lutenist, Yagudo Parasite, Yagudo Prior, Ooze, Ocean Crab, Bronze Box, Agas,
Moondrop, Memory Receptacle, Note written by Esha'ntarl, Promyvion - Holla sliver, Promyvion - Dem sliver, Promyvion - Mea
sliver, Polevik, Ordelle whetstone, Honor Sword, Gun of Trials, Beet Leafhopper, Detonator, Ordelle Chest Key, Orcish Fighter,
Torn-out pages, Goliath Beetle, Stroper, Buds Bunny, Swagger Spruce, Targe Beetle, Cunning Earring, Lumbering Horn, Rampaging
Horn, Lumbering Lambert, Bloodtear Baldurf, Rampaging Ram, Steelfleece Baldarich, Tremor Ram, Purple Belt, Operation Desert
Swarm, Today's Horoscope, Seasons Greetings, Perchond, Semih Lafihna, Glittersand, Evil Weapon, Sniping Bow, Paouala, Stray
Mary, Mary's Milk, Ornery Sheep, Fei'Yin Chest Key, Fei'Yin magic tome, Ore Golem, Underworld Bats, Healing the Land,
Novalmauge, Scythe of Trials, Mokumokuren, Spiral Hell, Rivernewort, Pyrodrake, Stamp sheet, Deadly Spider, Elayne, Ehrhard,
Leather Gorget, Savanna Rarab, Torn Epistle, Compound Eye Circlet, Legata, Blueblade Fell, Whisper of the Wyrmking, Hildolf,
Synergy Engineer, Fewell, Rotten Jam, Attohwa Ginseng, Gallinipper, Monarch Ogrefly, Ogrefly, Cofisephe, Tonberry blackboard,
Riche, Treasury Gold, Hematic Cyst, Willpower Torque, Bird Feather, Carrion Crow, Tiny Mandragora, Garhada Teak Lumber, Giant
Pugil, Fishtrap, Protozoan, Silver Owl, Tenshodo application form, Tenshodo Member's Card, Bumblebee, Huge Hornet, Insect Wing,
Beetle Shell, Stag Beetle, Dung Beetle, Hecteyes, Taisai, Scorpion Stinger, Maze Scorpion, Labyrinth Scorpion, Diplopod,
Imasuke, Dancing Weapon, Kaiser Sword, Map of the Dangruf Wadi, Apstaule, Magic Shop Parcel, Auction Parcel, Pub Parcel, Lauan
Shield, Bugaboo, Orcish Warlord, Star ring (tarnished), Star ring (indecipherable), Choral Justaucorps, Galmut, Time Hammer,
Joulet, Gallijaux, Ufanne, Moat Carp, Lu Shang's Fishing Rod, Testimonial, Purpleflash Brukdok, Orcish dried food, Fencing
Degen, Zon-Fobun, Cursepaper, Poison Cesti, Darksteel Ore, Gulemont, Gulemont's document, Phara, Barakbok, Gavotvut, Sword grip
material, Yasin's sword, Razor Axe, Copper Ore, Yabby Tanmikey, Old Sabertooth, Ranger's Necklace, Old tiger's fang, Letter from
Dalzakk, Deloknok, Bilopdop, San d'Orian martial arts scroll, Temple Gaiters, Lynx Baghnakhs, Artisan Moogle, Goblin Furrier,
Steel Ingot, Peridot, Wool Cloth, Turquoise, Painite, Cermet Chunk, Silk Cloth, Goshenite, Paktong Ingot, Moblinweave,
Rhodonite, Kopparnickel Ore, Scarlet Stone, Balloon Cloth, Shakudo Ingot, H.Q. Eft Skin, Iolite, Fomor Ranger, Fomor Thief,
Fomor Ninja, Fomor Samurai, Eft, Tartarus Eft, Corse, Arch Corse, Lynx Leather, Adaman Ingot, Lynx Hide, Fenrite, Rainbow
Thread, Smilodon Hide, Electrum Ingot, Cilice, Smilodon, Guttrix, Magical pattern, Gusgen Chest Key, Shk. Chest Key, Izabele,
Hunting Bear, Arminibit, Morjean, Dragon curse remedy, Cyranuce M Cutauleon, Drogaroga's Spine, The Rumor, Ten of Cups, Two of
Swords, Green Cape, Bozz, Abeaule, Malboro Vine, Maymunah, Parvipon, Rakuru-Rakoru, Data Analyzer and Logger EX, Tumbling
Truffle, Tottering Toby, Blubbery Bulge, Black Triple Stars, Drooling Daisy, Jolly Green, Sharp-Eared Ropipi, Buburimboo,
Daggerclaw Dracos, Trickster Kinetix, Gargantua, Shadow Eye, Poison Funguar, Stalking Sapling, Davoi Mush, Midnight Wings, Shoal
Pugil, Raptor, Phasma, Stone Golem, Ronta-Onta, Juroro, Edal-Tahdal, Ifrit Prime, Titan Prime, Leviathan Prime, Shiva Prime,
Fenrir Prime, Moon bauble, Whisper of the moon, Ordrynite, Cryptonberry Plaguer, Cryptonberry Stalker, Altiret, Eagle Button,
Gilt Glasses, Light Axe, Ambrosius, Canyon Rarab, Muddy Bar Tab, Odd Postcard, Damp Envelope, Shoalweed, Recluse Spider,
Invisible man sticker, Promise Badge, Galgalim, Earth Pendulum, Ildy-Goldy, Kukulcan's Staff, Mataligeat, Yum Kimil, Cotton
Headband, Jade Cryptex, Silver Engraving, Map of Wajaom Woodlands, Yagudo Glue, Yagudo Piper, Yagudo Drummer, Yagudo Chanter,
Dancer's Tights, Magic Sludge, Wizard's Petasos, Beastman Blood, Sheepskin, Leather Gloves, Vamorcote, Ahtu, Engraved Key,
Painting of a windmill, Linen Robe, Agapito, Honey, Maneating Hornet, Ginger Cookie, Doglix Muttsnout, Moxnix Nightgoggle,
Picklix Longindex, Fighter's Lorica, Valeriano, Ni'Ghu Nestfender, Mottled Quadav Egg, Parasite Skin, Fighter's Calligae,
Harnek, Elfriede, Quadav Stew, Bronze Quadav, Silver Quadav, Zircon Quadav, Chaos Elemental, Glowstone, Telepoint, Casting Wand,
Phairet, Supplies Order, Batagreens, Migratory Hippogryph, War Hoop, Witchfire Glen, King Truffle, Steaming Sheep invitation,
Speed Bow, Olid Funguar, Ellyllon, Andelain, Blue Peas, Brass Ring, Knuckles of Trials, Bodach, Axe of Trials, Greenman, Steel
Cyclone, Benita, Tete, Traveler's Hat, Mythril Earring, Selliste, Flamestone, Froststone, Galestone, Stormstone, Tidestone,
Astral Matter, Synergy Furnace, Portafurnace, Vounebariont, Taumila, Black Tiger Fang, Cotton Gloves, Zayhi-Bauhi, Raamimi,
Kalupa-Tawalupa, Rutango-Botango, Mulsum, Sigismund, Tohopka, Pugil Scales, Starfall Tear, Twinkle Tree, Fish Scale Shield, Pug
Pugil, Orastery, Nenne, Thyme moss, Cough medicine, Scroll of treasure, Leonhardt, Raginmund, Red Oven Mitt, Aileen's Delight,
Seven of Diamonds, Starmite, Starmite Shell, Toraimarai Canal, Tuning fork of earth, Earth Protocrystal, Whisper of tremors, Ice
Protocrystal, Tuning fork of ice, Whisper of frost, Shiva's Claws, Ice Belt, Ice Ring, Ferrol, Castilchat, Mini Fork of Ice,
Belgidiveau, Dahlia, Neutralizer, Goobbue Farmer, Heavy Axe, Huu Xalmo the Savage, Xalmo Feather, Temple Hose, Clarion Star,
Blue institute card, Bastok Trust permit, Gondebaud, Red institute card, San d'Oria Trust permit, Wetata, Green institute card,
West Sarutabaruta, East Sarutabaruta, Justice Badge, Extra-Fine File, Spruce Lumber, Magicked Steel, Goblin Oilman, Goblin
Hammerman, Goblin Leadman, Goblin Tollman, Nasus, Comitiolus, Comitolus, Mantrap, Habaneros, Black Curry, Mutton Tortilla,
Cache-nez, Gemini Falls, Gioh Ajihri, Twinstone Earring, Hill Lizard, Wrapped Bow, Koenigstiger, Gold Earring, Ice Arrow,
Hunter's Socks, Koh's letter, Vemalpeau, Najjar, Ullasa, Abyssal Demon, Arch Demon, Doom Demon, Living Key, Mique's paintbrush,
Strange sheet of paper, Three-eyed Prozpuz, Well Weight, Knight's confession, Gallant Surcoat, Maiden's Spring, Friar's Rope,
Justi, Morunaude, Calovour, Cupboard, Mistletoe, Small teacup, Walking Tree, Akta, Kuah Dakonsa, Girl in the Looking Glass,
Quadav Helm, Diabolos Prime, The Shrouded Maw, Pso'Xja pass, Shaman Garlic, Orcish Cursemaker, Miageau, Nouveil, Blessed
Waterskin, Cheval Water, Wing Pendant, Cheval River, Crimson orb, White orb, Pink orb, Red orb, Blood orb, Cursed orb, Orcish
crest, Quadav crest, Yagudo crest, Ruby Quadav, Joker card, Toraimarai Coffer Key, Guiding bell, Gigas Bonecutter, Gigas
Stonemason, Gigas Spirekeeper, Gigas Torturer, Magic Urn, Barbaroi Axe, Zacc, Enu, Fallen Star, Cactus Stems, Goltata, Rose
Wand, Oak Staff, Mythril Rod, New Moon Armlets, Jatan-Paratan, Yuli Yaam, Yung Yaam, Aramu-Paramu, Ruslan, Rosewood Lumber,
Rosewood Log, Chaupire, Faerie Piccolo, Divination Sphere, Astragalos, Block of Yagudo Glue, Cathedral Tapestry,
Pot of honey, Ten of Cups Card, Aissaville, Andagge, Coucheutand, Eumielle, Mailleronce, Remiotte""".replace("\n", " ").split(", ")


# Where the page has another name.
PAGES = {"Cait Sith": "Cait Sith (Character)", "Wandering Saplings": "Wandering Sapling", "Philosopher's Stone": "Phil. Stone",
         "Mandragora Dewdrop": "Mandra. Dewdrop", "Siren": "Siren (Notorious Monster)", "Rhapsody in Azure": '"Rhapsody in Azure"',
         "Gilgamesh": "Gilgamesh (Character)", "Rhapsody in White": '"Rhapsody in White"', "Rhapsody in Umber": '"Rhapsody in Umber"',
         "Rhapsody in Emerald": '"Rhapsody in Emerald"', "Rhapsody in Mauve": '"Rhapsody in Mauve"',
         "Copper A.M.A.N. Voucher": "Copper A.M.A.N. voucher", "Numbing Blossom": "Numbing blossom",
         "Chapuli horn": "Chapuli Horn (Key Item)", "Watercrafting": '"Watercrafting"',
         "Secrets of Runic Enhancement": '"Secrets of Runic Enhancement"', "Pulverizing": '"Pulverizing"',
         "Delectable Orobon Steak": "D. Oro. Steak", "Climbing": '"Climbing"', "Argus": "Argus (NPC)", "High Bear": "High Bear (A)",
         "Regine": "Regine (A)", "Rugiette": "Rugiette (A)", "Plateau Chestnut": "Plat. Chestnut", "Chocobo Blinkers": "Chocobo Blnk.",
         "Bonfire": "Bonfire (Monster)", "Naruru": "Naruru (A)", "Julio": "Julio (A)", "Aladoverre": "Aladoverre (A)",
         "Hungry Wolf": "Hungry Wolf (A)", "Giant Sheep Meat": "G. Sheep Meat", "Sieglinde": "Sieglinde (A)", "Exoroche": "Exoroche (A)",
         "Ponono": "Ponono (A)", "Red Ghost": "Red Ghost (A)", "Amoeban Pseudopod": "Amb. Pseudopod",
         "Broken Willow Fishing Rod": "Bkn. Willow Rod", "Willow Fishing Rod": "Willow Fish. Rod",
         "Chapi Galepilai": "Chapi Galepilai (A)", "Morlepiche": "Morlepiche (A)", "Ken": "Ken (A)",
         "Blank Gauger Plate": "B. Gauger Plate", "Alisa": "Alisa (A)", "Titus": "Titus (A)", "Chumimi": "Chumimi (A)",
         "Jack of Batons": "Jack of Batons (Monster)", "Jack of Coins": "Jack of Coins (Monster)",
         "Jack of Cups": "Jack of Cups (Monster)", "Jack of Swords": "Jack of Swords (Monster)",
         "Imperial Bronze Piece": "Imp. Brz. Piece", "Dancer's Testimony": "Dnc. Testimony", "Mahogany Lumber": "Mahogany Lbr.",
         "Revival Tree Root": "Revival Root", "Puppetmaster's Testimony": "Pup. Testimony", "Black Tiger Hide": "Tiger Hide",
         "Garlaige Coffer Key": "Grl. Coffer Key", "Eldieme Coffer Key": "Eld. Coffer Key", "Lanolin Cube": "Lanolin",
         "Eight of Cups": "Eight of Cups (Monster)", "Chameleon Diamond": "Chameleon Dia.",
         "Four-Leaf Mandragora Bud": "4Leaf Mandra Bud", "Three-Leaf Mandragora Bud": "3Leaf Mandra Bud",
         "Quadav Augury Shell": "Qdv. Augury Shell", "Yagudo Holy Water": "Yag. Holy Water", "Compound Eye Circlet": "Cmp. Eye Circlet",
         "Two-Leaf Mandragora Bud": "2Leaf Mandra Bud", "Garhada Teak Lumber": "Gar. Teak Lumber",
         "Lu Shang's Fishing Rod": "Lu Shang's F. Rod", "Mottled Quadav Egg": "Mottled Qdv. Egg", "Comitiolus": "Comitolus",
         "Toraimarai Coffer Key": "Tor. Coffer Key", "Rosewood Lumber": "Rosewood Lbr."}


def url(name):
    name = PAGES.get(name, name)
    return BASE + quote(name.replace("[S]", "(S)").replace(" ", "_"), safe="()_',!")


def links(names):
    """{name in our texts: page address}"""
    return {name: url(name) for name in [*TERMS, *names] if name}


def longer():
    """Longer names that hold a link name, which is not linked inside them; from tools/build_longer.py."""
    return json.loads((Path(__file__).parent / "longer.json").read_text(encoding="utf8"))["names"]


def texts(folder):
    """(licence, {quest id: its file}) of the texts copied from BG Wiki."""
    licence = json.loads((Path(folder) / "licence.json").read_text(encoding="utf8"))
    return licence, {f.stem: json.loads(f.read_text(encoding="utf8")) for f in Path(folder).glob("*.json") if f.name != "licence.json"}
