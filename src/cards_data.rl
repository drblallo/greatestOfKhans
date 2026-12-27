# Made by tools/make_cards.py from docs/cards/cards.csv and decks.csv. Don't edit it by hand.

# Kinds of cards. The first 4 are the khans, and those before UNITS are generals.
const KINDS = 63
const UNITS = 29
const COPIES = 168
# The first copies are the khans and the units, those with a disc.
const TROOPS = 113

# 16 digits for each kind: khan/general/unit/exhaustion, origin, bid, Strength, price, a 0, two for its home, and two for each action (1 move, 2 attack, 3 shoot, 4 buy, 5 recruit, 6 pillage, 7 rest, 8 gain, 9 order; and its number)
fun kinds_text() -> String:
    return "015400161221427202540013122142720354000712214272045400041221427211531016904271001144401890517100118340179051000011745012905100001164301690410000115540149071000011932014907100001162201590724100147310049042810014232005905100001483200590610000152430239071610015332023904151001263301390420000123430139051710012143013905100001335401090527100137320079041610016421021904300001642301790427200176330269042710018532001905141001823300290517100184220009042000019544030908200002155401422110000214430142111710021742015311261002163201712300000211330167220000021833016311100002121201281714100219220161371000021632018122100002483200512216100247310041261300024332005217100002492100581411100255320222112000025632022206211002524202331710000227440132211610022533013211100002243301321120000222440132271000023431007112061002382200913413000231120067133000026531020124200002631202082427100273320262171000027822026134200002872100112413000286220008212410028132002327100002842100331118100295430302212710029302030438172003000002871000000"s

# Four digits for each copy: its kind, and where it starts (a region, 59 for the box, or 60 plus the number of a people)
fun copies_text() -> String:
    return "006000600060016101610161026202620262036303630363291429143016301430143115311531153217321732173316331633603416341634603512351236163612366037183718371838043804380538633904390439043963400440054005410441054163422242224322432244234423442345134513461346134661471347134761476148134907490749074907491049104909490649624962500750075010500950095062510651065220522052205221532053215321542654265526552656015601560157005700570058025802580259035903590360306030613061300416051806170712081609141014111512041305140515231623171318131913201021072221231724262501260227002830625962596259625962596259625962596259625962596259625962596259625962596259625962596259625962596259625962596259625962596259"s

# The silver each people starts with
fun silver_text() -> String:
    return "5334"s

# The name of a card
fun card_name(Int kind) -> String:
    if kind == 0:
        return "Khan of the Mongols"s
    if kind == 1:
        return "Khan of the Kereyit"s
    if kind == 2:
        return "Khan of the Naiman"s
    if kind == 3:
        return "Khan of the Merkit"s
    if kind == 4:
        return "Bo'orchu"s
    if kind == 5:
        return "Muqali"s
    if kind == 6:
        return "Jebe"s
    if kind == 7:
        return "Sübe'etei"s
    if kind == 8:
        return "Qasar"s
    if kind == 9:
        return "Jürchedei"s
    if kind == 10:
        return "Quyildar"s
    if kind == 11:
        return "Boroqul"s
    if kind == 12:
        return "Dayir Usun"s
    if kind == 13:
        return "Qa'atai Darmala"s
    if kind == 14:
        return "Qudu"s
    if kind == 15:
        return "Megüjin Se'ültü"s
    if kind == 16:
        return "Yeke Cheren"s
    if kind == 17:
        return "Senggüm"s
    if kind == 18:
        return "Qadaq"s
    if kind == 19:
        return "Qori Shilemün"s
    if kind == 20:
        return "Kökse'ü Sabraq"s
    if kind == 21:
        return "Güchülük"s
    if kind == 22:
        return "Terge Emel"s
    if kind == 23:
        return "Mother Hö'elün"s
    if kind == 24:
        return "Alaqush"s
    if kind == 25:
        return "Quduqa Beki"s
    if kind == 26:
        return "Botoqui Tarqun"s
    if kind == 27:
        return "Yedi Inal"s
    if kind == 28:
        return "Barchuq Art Tegin"s
    if kind == 29:
        return "Uru'ut"s
    if kind == 30:
        return "Mangqut"s
    if kind == 31:
        return "Jürkin"s
    if kind == 32:
        return "Tayichi'ut"s
    if kind == 33:
        return "Nightguards"s
    if kind == 34:
        return "Quiverbearers"s
    if kind == 35:
        return "Uriangqai Smiths"s
    if kind == 36:
        return "Reserve Horses"s
    if kind == 37:
        return "Jalayir Riders"s
    if kind == 38:
        return "Uduyit Merkit"s
    if kind == 39:
        return "U'as Merkit"s
    if kind == 40:
        return "Qa'at Merkit"s
    if kind == 41:
        return "River Hunters"s
    if kind == 42:
        return "Chaqa'an Tatars"s
    if kind == 43:
        return "Alchi Tatars"s
    if kind == 44:
        return "Stockade Tatars"s
    if kind == 45:
        return "Jirgin"s
    if kind == 46:
        return "Tümen Tübegen"s
    if kind == 47:
        return "Olon Dongqayit"s
    if kind == 48:
        return "Khan's Bodyguards"s
    if kind == 49:
        return "Naiman Riders"s
    if kind == 50:
        return "Naiman Patrol"s
    if kind == 51:
        return "Storm Callers"s
    if kind == 52:
        return "Onggirat Riders"s
    if kind == 53:
        return "Camel Carts"s
    if kind == 54:
        return "Wall Guards"s
    if kind == 55:
        return "Önggüt Guides"s
    if kind == 56:
        return "Oyirat Guides"s
    if kind == 57:
        return "Kirgisut Falconers"s
    if kind == 58:
        return "Tumat Ambushers"s
    if kind == 59:
        return "Barqun Hunters"s
    if kind == 60:
        return "Idiqut's Riders"s
    if kind == 61:
        return "Uighur Scribes"s
    if kind == 62:
        return "Exhaustion"s
    return ""s

# The name of its picture
fun card_file(Int kind) -> String:
    if kind == 0:
        return "khan-mongol"s
    if kind == 1:
        return "khan-kereyit"s
    if kind == 2:
        return "khan-naiman"s
    if kind == 3:
        return "khan-merkit"s
    if kind == 4:
        return "bo-orchu"s
    if kind == 5:
        return "muqali"s
    if kind == 6:
        return "jebe"s
    if kind == 7:
        return "sube-etei"s
    if kind == 8:
        return "qasar"s
    if kind == 9:
        return "jurchedei"s
    if kind == 10:
        return "quyildar"s
    if kind == 11:
        return "boroqul"s
    if kind == 12:
        return "dayir-usun"s
    if kind == 13:
        return "qa-atai"s
    if kind == 14:
        return "qudu"s
    if kind == 15:
        return "megujin"s
    if kind == 16:
        return "yeke-cheren"s
    if kind == 17:
        return "senggum"s
    if kind == 18:
        return "qadaq"s
    if kind == 19:
        return "qori-shilemun"s
    if kind == 20:
        return "kokse-u"s
    if kind == 21:
        return "guchuluk"s
    if kind == 22:
        return "terge-emel"s
    if kind == 23:
        return "ho-elun"s
    if kind == 24:
        return "alaqush"s
    if kind == 25:
        return "quduqa"s
    if kind == 26:
        return "botoqui"s
    if kind == 27:
        return "yedi-inal"s
    if kind == 28:
        return "barchuq"s
    if kind == 29:
        return "uruut"s
    if kind == 30:
        return "mangqut"s
    if kind == 31:
        return "jurkin"s
    if kind == 32:
        return "tayichiut"s
    if kind == 33:
        return "nightguards"s
    if kind == 34:
        return "quiverbearers"s
    if kind == 35:
        return "smiths"s
    if kind == 36:
        return "reserve-horses"s
    if kind == 37:
        return "jalayir-riders"s
    if kind == 38:
        return "uduyit"s
    if kind == 39:
        return "uas"s
    if kind == 40:
        return "qaat"s
    if kind == 41:
        return "river-hunters"s
    if kind == 42:
        return "chaqaan"s
    if kind == 43:
        return "alchi"s
    if kind == 44:
        return "stockade-tatars"s
    if kind == 45:
        return "jirgin"s
    if kind == 46:
        return "tubegen"s
    if kind == 47:
        return "dongqayit"s
    if kind == 48:
        return "bodyguards"s
    if kind == 49:
        return "naiman-riders"s
    if kind == 50:
        return "naiman-patrol"s
    if kind == 51:
        return "storm-callers"s
    if kind == 52:
        return "onggirat-riders"s
    if kind == 53:
        return "camel-carts"s
    if kind == 54:
        return "wall-guards"s
    if kind == 55:
        return "onggut-guides"s
    if kind == 56:
        return "oyirat-guides"s
    if kind == 57:
        return "falconers"s
    if kind == 58:
        return "tumat"s
    if kind == 59:
        return "barqun-hunters"s
    if kind == 60:
        return "idiqut-riders"s
    if kind == 61:
        return "scribes"s
    if kind == 62:
        return "exhaustion"s
    return ""s

# Its special rule, or the order of a general
fun card_text(Int kind) -> String:
    if kind == 0:
        return "When you lose his last card, you are out."s
    if kind == 1:
        return "When you lose his last card, you are out."s
    if kind == 2:
        return "When you lose his last card, you are out."s
    if kind == 3:
        return "When you lose his last card, you are out."s
    if kind == 4:
        return "Take a unit card from your discard pile. You may play it this turn."s
    if kind == 5:
        return "Two of your units in the same region may each do Move 1 or Attack +0."s
    if kind == 6:
        return "One of your units does Shoot +2, up to two regions away."s
    if kind == 7:
        return "One of your units does Move 4, and gets no exhaustion."s
    if kind == 8:
        return "One of your units does Shoot +3."s
    if kind == 9:
        return "One of your units does Attack +3. If it wins, it may do it once more."s
    if kind == 10:
        return "One of your units does Attack +5. Then this card leaves the game."s
    if kind == 11:
        return "Until your next turn, the first unit you lose stays: move its disc to your khan and keep its card."s
    if kind == 12:
        return "Pay a khan 2 silver. Until your next turn, he can't attack you."s
    if kind == 13:
        return "One of your units does Move 2, and may pass through enemies."s
    if kind == 14:
        return "One of your units does Attack +1, or Attack +4 if you have lost a unit since your last turn."s
    if kind == 15:
        return "Until your next turn, your units in one region have +2 Strength when attacked."s
    if kind == 16:
        return "Until your next turn, a unit that beats one of yours loses a card too."s
    if kind == 17:
        return "Buy off an enemy unit beside one of your discs: pay its price and 1 more. One card of it joins you."s
    if kind == 18:
        return "Your khan does Move 2, and may pass through enemies."s
    if kind == 19:
        return "One of your units does Attack +1, or Attack +3 if you have already attacked this turn."s
    if kind == 20:
        return "Look at the top 3 cards of your deck, and put them back in any order."s
    if kind == 21:
        return "All your discs in one region do Move 2 together."s
    if kind == 22:
        return "Until your next turn, nobody can attack your discs in one region."s
    if kind == 23:
        return "Take the top card where you have a disc, if it is a unit. If not, it goes to the bottom."s
    if kind == 24:
        return "Look at a khan's hand, and discard one card of it."s
    if kind == 25:
        return "Two of your units each do Move 2, and get no exhaustion."s
    if kind == 26:
        return "A khan with a disc beside one of yours gets 2 exhaustion cards."s
    if kind == 27:
        return "Take 3 silver."s
    if kind == 28:
        return "Put up to 2 exhaustion cards from your hand or discard pile back in the box. One of your units may move 1 region for each."s
    if kind == 29:
        return "+1 Strength when attacked, if another of your units stands with it."s
    if kind == 31:
        return "Pay 1 silver to use this card."s
    if kind == 35:
        return "Also: your next fight this turn has +2 Strength."s
    if kind == 41:
        return "Also: look at the top card of any one location."s
    if kind == 51:
        return "After shooting, flip a card. If its bid is odd, you get 2 exhaustion cards."s
    if kind == 56:
        return "Moves with this card give no exhaustion."s
    return ""s

# The name of a general's order
fun order_name(Int kind) -> String:
    if kind == 4:
        return "Win Back"s
    if kind == 5:
        return "Left Wing"s
    if kind == 6:
        return "The Arrow"s
    if kind == 7:
        return "Pursuit"s
    if kind == 8:
        return "Bowshot"s
    if kind == 9:
        return "Break the Wave"s
    if kind == 10:
        return "First Charge"s
    if kind == 11:
        return "Tend the Wounded"s
    if kind == 12:
        return "Make Peace"s
    if kind == 13:
        return "Into the Woods"s
    if kind == 14:
        return "For the Father"s
    if kind == 15:
        return "Stockade"s
    if kind == 16:
        return "Hidden Knives"s
    if kind == 17:
        return "False Feast"s
    if kind == 18:
        return "Three Days"s
    if kind == 19:
        return "Last Wave"s
    if kind == 20:
        return "Old Soldier"s
    if kind == 21:
        return "Go West"s
    if kind == 22:
        return "Submit"s
    if kind == 23:
        return "Turn Them Back"s
    if kind == 24:
        return "Warning"s
    if kind == 25:
        return "The Guide"s
    if kind == 26:
        return "Forest Trail"s
    if kind == 27:
        return "White Falcons"s
    if kind == 28:
        return "Fifth Son"s
    return ""s

const KHAN_MONGOL = 0
const KHAN_KEREYIT = 1
const KHAN_NAIMAN = 2
const KHAN_MERKIT = 3
const BO_ORCHU = 4
const MUQALI = 5
const JEBE = 6
const SUBE_ETEI = 7
const QASAR = 8
const JURCHEDEI = 9
const QUYILDAR = 10
const BOROQUL = 11
const DAYIR_USUN = 12
const QA_ATAI = 13
const QUDU = 14
const MEGUJIN = 15
const YEKE_CHEREN = 16
const SENGGUM = 17
const QADAQ = 18
const QORI_SHILEMUN = 19
const KOKSE_U = 20
const GUCHULUK = 21
const TERGE_EMEL = 22
const HO_ELUN = 23
const ALAQUSH = 24
const QUDUQA = 25
const BOTOQUI = 26
const YEDI_INAL = 27
const BARCHUQ = 28
const URUUT = 29
const MANGQUT = 30
const JURKIN = 31
const TAYICHIUT = 32
const NIGHTGUARDS = 33
const QUIVERBEARERS = 34
const SMITHS = 35
const RESERVE_HORSES = 36
const JALAYIR_RIDERS = 37
const UDUYIT = 38
const UAS = 39
const QAAT = 40
const RIVER_HUNTERS = 41
const CHAQAAN = 42
const ALCHI = 43
const STOCKADE_TATARS = 44
const JIRGIN = 45
const TUBEGEN = 46
const DONGQAYIT = 47
const BODYGUARDS = 48
const NAIMAN_RIDERS = 49
const NAIMAN_PATROL = 50
const STORM_CALLERS = 51
const ONGGIRAT_RIDERS = 52
const CAMEL_CARTS = 53
const WALL_GUARDS = 54
const ONGGUT_GUIDES = 55
const OYIRAT_GUIDES = 56
const FALCONERS = 57
const TUMAT = 58
const BARQUN_HUNTERS = 59
const IDIQUT_RIDERS = 60
const SCRIBES = 61
const EXHAUSTION = 62
