import action
import bounded_arg
import table

# The greatest of Khans, part one: the steppe. docs/steppe-first-draft.md has the rules, and src/table.rl what each of them does.
@classes
act play() -> Game:
    frm acting = -1
    act set_players_count(frm BInt<3, 5> players)
    frm t : Table
    act shuffle_cards(BInt<0, 256> luck)
    mix(t, luck.value)
    act deal_peoples(BInt<0, 256> luck)
    mix(t, luck.value)
    set_up(t, players.value)
    frm seat : BInt<0, 5>
    frm region = 0
    while !t.over:
        acting = -1
        act draw_cards(BInt<0, 256> luck)
        mix(t, luck.value)
        start_round(t)
        seat.value = 0
        while seat.value != players.value:
            if t.warlords[seat.value].playing:
                acting = seat.value + 0
                act commit(Slot card) { t.warlords[acting].hand[card.value].value != -1 }
                commit_card(t, acting, card.value)
            seat.value = seat.value + 1
        show_bids(t)
        while !t.over and next_in_turn(t) != -1:
            start_turn(t, next_in_turn(t))
            while turn_goes_on(t):
                acting = t.turn + 0
                actions:
                    act play_card(Slot card, Slot choice) { can_play(t, card.value, choice.value) }
                        start_card(t, card.value, choice.value)
                    act end_turn()
                        t.turn_over = true
                if !t.turn_over:
                    if must_choose_army(t):
                        act use_army(ArmyId army) { t.targets[army.value] }
                        t.army = army.value + 0
                    if t.act_code == MOVE:
                        mark_reach(t, t.army, steps_of(t, t.army, t.number))
                        act move_to(RegionId to) { t.spots[to.value] }
                        march(t, t.army, to.value, steps_of(t, t.army, t.number), t.kind == OYIRAT_GUIDES)
                    else if t.act_code == BUY:
                        look(t)
                        actions:
                            act buy_card(Slot which) { can_buy(t, which.value) }
                                buy(t, which.value)
                            act buy_nothing()
                                buy(t, -1)
                    else if t.act_code == FORCE:
                        force(t)
                    else if t.act_code == PILLAGE:
                        pillage(t)
                    else if t.act_code == GAIN:
                        gain(t)
                    else if t.act_code == REST:
                        if t.kind != EXHAUSTION and has_hurt(t, t.turn):
                            actions:
                                act heal(ArmyId army) { t.targets[army.value] }
                                    rest(t, army.value)
                                act heal_nobody()
                                    rest(t, -1)
                        else:
                            rest(t, -1)
                    else:
                        t.fighting = mark_foes(t)
                        while t.fighting:
                            actions:
                                act attack(ArmyId foe) { t.targets[foe.value] }
                                    start_fight(t, foe.value)
                                act stop_attacking() { t.again }
                                    t.fighting = false
                            if t.fighting:
                                if t.kind == QUYILDAR:
                                    actions:
                                        act charge()
                                            t.charged = true
                                        act hold_back()
                                if khan_can_leave(t):
                                    acting = t.armies[QADAQ].owner + 0
                                    actions:
                                        act khan_leaves(RegionId to) { t.spots[to.value] }
                                            t.armies[t.warlords[acting].people].region = to.value + 0
                                        act khan_stays()
                                    acting = t.turn + 0
                                region = t.armies[t.foe].region + 0
                                fight(t)
                                if t.won:
                                    if !foe_is_general(t):
                                        beaten_khan(t)
                                    else if foe_is_caught(t):
                                        if can_keep(t):
                                            actions:
                                                act keep_general()
                                                    settle_caught(t, true)
                                                act send_general_home()
                                                    settle_caught(t, false)
                                        else:
                                            settle_caught(t, false)
                                    else if t.foe == DAYIR_USUN and t.warlords[t.armies[DAYIR_USUN].owner].silver > 1:
                                        acting = t.armies[DAYIR_USUN].owner + 0
                                        actions:
                                            act pay_them()
                                                pay_off(t)
                                            act get_hurt()
                                                hurt_foe(t)
                                        acting = t.turn + 0
                                    else:
                                        hurt_foe(t)
                                    if !t.over:
                                        if mark_retreat(t) == 1:
                                            retreat(t, only_spot(t))
                                        else if mark_retreat(t) != 0:
                                            acting = t.armies[t.foe].owner + 0
                                            act retreat_to(RegionId to) { t.spots[to.value] }
                                            retreat(t, to.value)
                                            acting = t.turn + 0
                                        move_in(t, region)
                                if jebe_can_ride(t):
                                    acting = t.armies[JEBE].owner + 0
                                    actions:
                                        act ride_on(RegionId to) { t.spots[to.value] }
                                            march(t, JEBE, to.value, 1, false)
                                        act stay()
                                    acting = t.turn + 0
                                t.again = attacks_again(t)
                                t.fighting = t.again
                    if t.scouting and !t.over:
                        actions:
                            act scout(RegionId at) { count_in(t, at.value) != 0 }
                                peek(t, at.value)
                            act scout_nowhere()
                    finish_card(t)
            finish_turn(t)
        if !t.over and t.round >= FIRST_ASSEMBLY:
            hold_assembly(t)
