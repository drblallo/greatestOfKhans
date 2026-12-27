import action
import bounded_arg
import table

# The greatest of Khans, part one: the steppe. docs/steppe.md has the rules, and src/table.rl what each of them does.
@classes
act play() -> Game:
    frm acting = -1
    act set_players_count(frm BInt<3, 5> players)
    frm t : Table
    act shuffle_cards(Luck luck)
    mix(t, luck.value)
    act cut_cards(Luck luck)
    mix(t, luck.value)
    act deal_peoples(Luck luck)
    mix(t, luck.value)
    set_up(t, players.value)
    frm seat : BInt<0, 5>
    frm count = 0
    while !t.over:
        acting = -1
        act draw_cards(Luck luck)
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
                    # Where a general or a unit works, if it can be more than one place
                    if needs_region(t.act_code) or guard_needs_region(t):
                        if t.act_code == GUARD:
                            count = mark_own_regions(t)
                        else:
                            count = mark_regions(t)
                        if count == 1:
                            choose_region(t, only_spot(t))
                        else:
                            act pick_region(RegionId at) { t.spots[at.value] }
                            choose_region(t, at.value)
                    if t.act_code == PEACE or t.act_code == WARN or t.act_code == TIRE:
                        if mark_seats(t) == 1:
                            choose_seat(t, only_seat(t))
                        else:
                            act pick_warlord(Seat other) { t.seats[other.value] }
                            choose_seat(t, other.value)
                    if t.act_code == WARN:
                        act discard_card(Slot which) { is_looked_at(t, which.value) }
                        discard_theirs(t, which.value)
                    else if t.act_code == BUY:
                        look(t)
                        actions:
                            act buy_card(Slot which) { can_buy(t, which.value) }
                                buy(t, which.value)
                            act buy_nothing()
                                buy(t, -1)
                    else if t.act_code == RECRUIT:
                        recruit(t)
                    else if t.act_code == PILLAGE:
                        pillage(t)
                    else if t.act_code == TAKE:
                        take_top(t)
                    else if t.act_code == GAIN:
                        gain(t)
                    else if t.act_code == REST:
                        rest(t)
                    else if t.act_code == GUARD:
                        swear(t)
                    else if t.act_code == RECALL:
                        if mark_recall(t) == 1:
                            recall(t, only_target(t))
                        else:
                            act recall_unit(OwnDisc disc) { t.targets[own_disc(t, disc.value)] }
                            recall(t, own_disc(t, disc.value))
                    else if t.act_code == BRIBE:
                        mark_bribes(t)
                        act buy_off(DiscId disc) { t.foes[disc.value] }
                        choose_bribed(t, disc.value)
                        if !knows_bribed(t):
                            if mark_havens(t) == 1:
                                choose_region(t, only_spot(t))
                            else:
                                act pick_region(RegionId at) { t.spots[at.value] }
                                choose_region(t, at.value)
                        bribe(t)
                    else if t.act_code == SORT:
                        look_at_own(t)
                        while looked_count(t) > 1:
                            act put_back(Slot which) { is_looked_at(t, which.value) }
                            put_back(t, which.value)
                        if looked_count(t) == 1:
                            put_back(t, first_looked(t))
                    else if t.act_code == TOGETHER:
                        choose_group(t)
                        act move_to(RegionId to) { t.spots[to.value] }
                        march(t, to.value)
                    # Units that move or fight, one after another
                    while t.left != 0 and !t.over and t.warlords[t.turn].playing:
                        count = mark_actors(t)
                        if count == 0:
                            t.left = 0
                        else if count == 1 and !t.optional:
                            choose_disc(t, only_target(t))
                        else:
                            actions:
                                act use_disc(OwnDisc disc) { t.targets[own_disc(t, disc.value)] }
                                    choose_disc(t, own_disc(t, disc.value))
                                act stop() { t.optional }
                                    t.left = 0
                                    t.disc = -1
                        t.fighting = t.disc != -1
                        while t.fighting:
                            t.fighting = false
                            actions:
                                act move_to(RegionId to) { t.spots[to.value] }
                                    march(t, to.value)
                                act attack(DiscId foe) { t.foes[foe.value] }
                                    fight(t, foe.value)
                                    settle(t)
                                    # The winner over a khan may keep his cards
                                    while can_keep_any(t):
                                        acting = t.heir + 0
                                        actions:
                                            act keep_card(KindId kind) { can_keep(t, kind.value) }
                                                keep(t, kind.value)
                                            act keep_no_more()
                                                let_go(t)
                                    let_go(t)
                                    acting = t.turn + 0
                                    count = mark_retreat(t)
                                    if count == 1:
                                        retreat(t, only_spot(t))
                                    else if count != 0:
                                        acting = t.discs[t.foe].owner + 0
                                        act retreat_to(RegionId to) { t.spots[to.value] }
                                        retreat(t, to.value)
                                        acting = t.turn + 0
                                    move_in(t)
                                    t.fighting = attacks_again(t)
                                    t.again = t.fighting
                                act stop_attacking() { t.again }
                                    t.again = false
                        next_unit(t)
                    if t.scouting and !t.over:
                        actions:
                            act scout(RegionId at) { count_in(t, at.value) != 0 }
                                peek(t, at.value)
                            act scout_nowhere()
                    finish_card(t)
            finish_turn(t)
        if !t.over:
            pay_hordes(t)
        if !t.over and t.round == LAST_ROUND:
            end_by_time(t)
