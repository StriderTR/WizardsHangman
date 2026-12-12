"""Word list for the spooky wizard hangman (magic, spooky, medieval, legendary names). 4-8 letters, A-Z only."""
MAGIC = """
magic spell charm curse hex jinx wand staff rune runes potion elixir brew cauldron witch wizard sorcery sorcerer
mage mystic arcane occult omen portent prophecy seer oracle sage druid warlock coven enchant enchanter conjure
summon banish ritual relic amulet talisman tome grimoire scroll crystal orb sigil glyph mirage illusion
wizardry magical spellbook potions charms hexes curses wands witches mystery secret riddle puzzle shadow
sprite pixie fairy elf elves gnome dwarf goblin troll ogre giant dragon wyrm griffin unicorn phoenix hydra
basilisk centaur kraken chimera golem gargoyle imp demon devil fiend spirit specter spectre wraith banshee
phantom ghost ghoul zombie mummy vampire werewolf wolf bat raven crow owl cat toad newt spider snake serpent
""".split()
SPOOKY = """
spooky eerie creepy haunted haunt grave tomb crypt coffin skull bones bone skeleton cobweb web dungeon
cellar attic tower turret moat dark darkness gloom gloomy midnight moon moonlight night nightmare dread
fear fright terror scream shriek howl moan wail chill shiver shudder cursed doomed doom death dead undead
soul souls ghostly spectral cemetery graveyard tombstone casket mist fog murky shadows torch torches candle
candles lantern flame ember embers ash ashes bats raven ravens cackle cackling pumpkin scarecrow lurk lurking
""".split()
MEDIEVAL = """
sword swords dagger blade axe spear lance shield armor armour helmet helm mail knight knights squire page
king queen prince princess duke duchess baron earl lord lady noble royal crown throne scepter castle castles
fortress keep rampart battlement drawbridge portcullis gate gallows gibbet noose rope hangman dungeon
kingdom realm empire village hamlet manor abbey monk friar priest bishop pilgrim quest crusade crusader
joust jousting tourney banner herald crest shield archer arrow arrows bow crossbow catapult trebuchet siege
bard minstrel jester fool peasant serf yeoman miller smith blacksmith anvil forge tavern inn ale mead feast
banquet goblet chalice dragon steed horse charger saddle stirrup tapestry parchment candle chamber
""".split()
LEGEND = """
merlin arthur lancelot galahad gawain percival tristan isolde mordred morgana guinevere camelot avalon
excalibur gandalf robin hood marian merlin nimue oberon titania puck faust dracula beowulf grendel
roland charlemagne richard saladin joan siegfried odin thor loki freya
""".split()

EXTRA = """
lore aura ward bane fate pact rite seal veil vial gems gold dusk dawn fire wind tide star yeti fang claw wing tail horn hoof
mane lair cave glow lich mana dire fell grim hall cell bell gong lute harp drum pipe song hymn pray herb root bark leaf vine
moss fern rose lily wort soot ooze slug worm frog bog fen mire pond lake isle shore reef wave gale rain hail snow ice cold
hawk kite lark wren swan duck stag boar hart hare mole bear lynx fox deer ram mule coin ring jade opal ruby onyx iron tin
lead silk wool lace pelt hide bolt dart pike mace club whip keys lock wall flag army foe ally duel feud raid flee tune jest
orcs gate spur hilt tusk beak talon scale roar howl hiss buzz glint flash spark beam gleam shine glow dust sand rock stone
pebble gravel cliff peak vale dale glen moor heath marsh swamp bog wood grove glade forest thicket hedge briar bramble thorn
thorns nettle willow oak elm ash yew pine birch cedar maple hazel holly ivy mistletoe acorn berry berries apple plum cherry
pear grape wheat barley oats rye bread cheese honey butter cream milk wine beer cider stew soup roast boar pie tart cake
sage thyme mint basil rosemary garlic onion leek herb herbs poison venom toxin antidote tonic salve balm cure remedy heal
healer potion draught philter nectar dew frost freeze thaw blaze inferno scorch singe smoke cinder flint tinder kindle fuse
lightning thunder storm tempest gust breeze cyclone quake tremor flood tidal wave abyss chasm gorge canyon cavern grotto
tunnel passage portal gateway doorway window ladder stairs steps spiral cellar vault chamber hall corridor balcony parapet
turret spire steeple belfry bell chapel altar pew shrine temple cloister convent abbey priory manor estate garden orchard
meadow pasture field farm barn stable kennel coop mill well fountain bridge ford ferry harbor port dock wharf anchor sail mast
ship boat galley longship raft oar paddle net trap snare cage chain shackle fetter manacle dungeon prison jailer warden guard
guards sentry watch watchman scout spy rogue thief bandit outlaw brigand pirate buccaneer rover ranger hunter tracker trapper
fisher sailor captain admiral general marshal sergeant soldier warrior fighter champion hero heroic villain traitor rebel
tyrant despot regent chancellor steward bailiff sheriff judge court trial verdict sentence exile banished outcast hermit
recluse pilgrim wanderer stranger beggar vagrant orphan widow widower bride groom wedding festival fair market merchant trader
peddler tinker tailor weaver cobbler potter baker brewer cooper mason carpenter thatcher glazier fletcher bowyer farrier
saddler tanner dyer fuller chandler scribe clerk scholar student tutor teacher master apprentice novice initiate acolyte
adept wizard mystic shaman druidic pagan heathen idol totem charmed bewitch hexed jinxed spellbound entranced hypnotic dazed
sleep slumber dream dreams vision visions trance phantasm apparition haunting poltergeist revenant lurker creeper stalker
prowler howler growler snarler beast monster creature critter brute savage feral wild untamed tame docile gentle fierce
bold brave valor courage honor glory fame legend myth fable saga epic ballad verse rhyme riddles enigma puzzle clue hint
secret hidden buried treasure hoard plunder loot booty fortune riches jewel jewels gemstone diamond emerald sapphire topaz
garnet amber quartz agate beryl coral ivory ebony bronze copper silver golden iron steel pewter brass chrome obsidian granite
marble slate flagstone cobble cobbles thatch timber beam plank rafter lintel arch archway pillar column buttress gargoyles
moonbeam starlight sunbeam twilight sunset sunrise daybreak nightfall evening morning noon dusk
""".split()
def words():
    seen=set();out=[]
    for x in MAGIC+SPOOKY+MEDIEVAL+LEGEND+EXTRA:
        x=x.upper()
        assert x.isalpha() and x.isascii(),x
        if 4<=len(x)<=8 and x not in seen:
            seen.add(x);out.append(x)
    return out
if __name__=='__main__':
    w=words();print(len(w),sum(len(x)+1 for x in w),'bytes');
    import collections;print(sorted(collections.Counter(len(x) for x in w).items()))
