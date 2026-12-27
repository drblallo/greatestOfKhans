# Made by tools/make_cards.py from docs/cards/cards.csv and decks.csv. Don't edit it by hand.

# Kinds of cards. The first 29 are khans and generals, who are also armies on the board.
const KINDS = 63
const ARMIES = 29
const COPIES = 160

# 16 digits for each kind: khan/general/unit/exhaustion, origin, bid, Strength, price, a 0, two for its home, and two for each action (1 move, 2 attack, 3 shoot, 4 buy, 5 force, 6 pillage, 7 rest, 8 gain; and its number)
fun kinds_text() -> String:
    return "015400161221427202540013122142720354000712214272045400041221427211531016124271001144401811227200118340171231510011745012132161001164301632115100115540142311000011932014221100001162201512724100147310041242810014232005215111001483200512216100152430232261710015332023215141001263301311425100123430132211710012143013225100001335401022117100137320071261410016421021431181001642301742735100176330261242710018532001124251001823300221317100184220008242110019544030211182002155401422110000214430142111710021742015311261002163201712520000211330167220410021833016311141002121201281714100219220161371000021632018122141002483200512216100247310041261300024332005215171002492100581411100255320222112000025632022206211002524202331715100227440132211610022533013211151002243301321120000222440132271410023431007112051612382200913413000231120067133000026531020124200002631202082427100273320262171510027822026134200002872100112413000286220008212410028132002325171002842100331118100295430302212710029302030438172003000002871000000"s

# Four digits for each copy: its kind, and where it starts (a region, 59 for the box, or 60 plus the number of a people)
fun copies_text() -> String:
    return "0816341633163616181319134513461347134813490749075007390439043804410414051305400540053805410506172317321732173217051837183718371807123512351236120914101429142914301430141115311531153115152316234423442344234222422243224322522052205220532022215221532153212426542654265526552625015601560156012602580258025802270057005700570059035903590328306030603061306130201049104910501050095009490951065106490600600460346034603360336030603660016117614561466146614761476147610262216249624962496249625062506203631263386338633963396340634163625962596259625962596259625962596259625962596259625962596259625962596259625962596259625962596259625962596259625962596259"s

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

# Its special rule
fun card_text(Int kind) -> String:
    if kind == 0:
        return "When he has no standards left, you are out."s
    if kind == 1:
        return "When he has no standards left, you are out."s
    if kind == 2:
        return "When he has no standards left, you are out."s
    if kind == 3:
        return "When he has no standards left, you are out."s
    if kind == 4:
        return "Once a round, a unit that would go home after a fight goes to your discard pile."s
    if kind == 5:
        return "+2 Strength when this army is attacked."s
    if kind == 6:
        return "After this army fights, you may move it one region."s
    if kind == 7:
        return "Entering mountains or desert gives this army no exhaustion."s
    if kind == 8:
        return "This army may shoot two regions away."s
    if kind == 9:
        return "When this army wins an attack, it may attack again with the same card."s
    if kind == 10:
        return "Before you flip in a fight, you may send this card home for +3 Strength."s
    if kind == 11:
        return "When this army loses a fight, its unit goes to your discard pile, not home."s
    if kind == 12:
        return "When this army would be hurt, you may pay the attacker 2 silver instead."s
    if kind == 13:
        return "+2 Strength when attacked in a forest or mountains."s
    if kind == 14:
        return "This army may retreat two regions."s
    if kind == 15:
        return "+1 Strength when this army is attacked."s
    if kind == 16:
        return "When this army loses to an attack, the attacker's card goes home too."s
    if kind == 17:
        return "Enemies beside this army need one more step to move."s
    if kind == 18:
        return "When this army is attacked, your khan may first leave a region beside it."s
    if kind == 19:
        return "+2 Strength if you have attacked already this round."s
    if kind == 20:
        return "+1 Strength in mountains."s
    if kind == 21:
        return "When this army loses a fight, take 1 silver."s
    if kind == 22:
        return "Other warlords pay 1 silver to attack this army."s
    if kind == 23:
        return "Once a round, a unit bought by this army costs 1 silver less."s
    if kind == 24:
        return "This army and those beside it cross border walls freely."s
    if kind == 25:
        return "Your armies beside this one ignore exhaustion from terrain."s
    if kind == 26:
        return "An enemy that ends its move beside this army gains an exhaustion card."s
    if kind == 27:
        return "When you buy a card with this army, look at one more."s
    if kind == 28:
        return "Once a round, this army may use an exhaustion card as \"Move 1\"."s
    if kind == 29:
        return "If this unit loses an attack, it goes to your discard pile, not home."s
    if kind == 31:
        return "Pay 1 silver to use this card."s
    if kind == 35:
        return "Also: your next fight this turn has +2 Strength."s
    if kind == 41:
        return "Also: look at the top card of any one location."s
    if kind == 51:
        return "After shooting, flip a card. If its bid is odd, your army gains 2 exhaustion cards."s
    if kind == 56:
        return "Moves with this card give no exhaustion."s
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
