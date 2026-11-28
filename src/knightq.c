/* RighteousHack: the Knight quest home, King Constantine's castle in Silene.
   Stall purchase bits live in u.uevent.knight_stalls. EDITLEVEL 20. */

#include "hack.h"

/* Kni-strt is 76x21, centered and never flipped: plan column 0 is level x = 3,
   rows are unchanged. */
#define KX(c) ((coordxy) ((c) + 3))

#define N_STALLS 4
#define KNIGHT_SHOP_ARMOURY    1
#define KNIGHT_SHOP_APOTHECARY 2

struct stable_stall {
    coordxy gx, gy;     /* gate coordinates in plan space */
    coordxy x1, x2;     /* stall interior x range in plan space */
    coordxy y1, y2;     /* stall interior y range in plan space */
    coordxy sx, sy;     /* initial steed spot in plan space */
    const char *steed;  /* verbatim name for the offer line */
    int price;          /* gold cost */
};

static const struct stable_stall stalls[N_STALLS] = {
    {  3, 4,  2,  4, 2, 3,  3, 2, "pony",      500 },
    {  7, 4,  6,  8, 2, 3,  7, 2, "horse",    2500 },
    { 11, 4, 10, 12, 2, 3, 11, 2, "horse",    2500 },
    { 15, 4, 14, 16, 2, 3, 15, 2, "warhorse", 7500 }
};

static const short pasture_mons[] = { PM_NEWT, PM_GECKO, PM_IGUANA };

static const short marsh_edge_mons[] = {
    PM_NEWT, PM_GECKO, PM_IGUANA, PM_BABY_CROCODILE, PM_GIANT_BEETLE
};

static const short deep_fen_mons[] = {
    PM_LIZARD, PM_BABY_CROCODILE, PM_WATER_MOCCASIN, PM_SNAKE,
    PM_BABY_RED_DRAGON
};

static const short marsh_heart_mons[] = {
    PM_CROCODILE, PM_COBRA, PM_PIT_VIPER, PM_BABY_RED_DRAGON
};

static const short armoury_stock[] = {
    SADDLE, LANCE, LONG_SWORD, PLATE_MAIL, RING_MAIL, HELMET, LARGE_SHIELD,
    GAUNTLETS_OF_DEXTERITY, GAUNTLETS_OF_POWER, GAUNTLETS_OF_FUMBLING,
    HIGH_BOOTS, CARROT, APPLE
};

#define N_GUARDS 8

struct castle_guard {
    coordxy x, y;       /* post in plan space */
    const char *line;   /* verbatim #chat line */
};

static const char guard_hint[] =
    "Beware the marshes beyond the stair, good knight. The mire will hold fast a man on foot, but a steed beareth his rider over it lightly.";

static const struct castle_guard guards[N_GUARDS] = {
    { 36,  9, guard_hint },
    { 36, 11, "The princess Isabel is fair beyond any maid in Silene. Her beauty is renowned in every land." },
    { 48, 12, guard_hint },
    { 54, 14, "The King hath fasted and prayed many days that the Lord would send a deliverer." },
    { 51, 10, "Ixoth came up out of the marshes and poisoned the waters. No herd will drink of them now." },
    { 59, 10, "The King's treasury is sealed. It shall not be opened until the dragon be slain." },
    { 67, 10, "The Captain of the Guards letteth no untried knight pass to the marshes." },
    { 66,  8, "The princess was taken at the brook as she went out to draw water. We heard her cry, but the beast was swift." }
};

static const coord captain_aside[] = {
    { 73, 18 }, { 74, 20 }, { 71, 18 }
};

staticfn int stall_at_gate(coordxy, coordxy);
staticfn struct monst *find_stablemaster(void);
staticfn int guard_at_post(coordxy, coordxy);
staticfn void captain_step_aside(struct monst *);
staticfn int knight_shop_kind(struct mkroom *);
staticfn int knight_shk_kind(struct monst *);
staticfn struct monst *knight_find_isabel(void);
staticfn void knight_open_treasury(void);
staticfn void knight_isabel_follow(struct monst *);
staticfn boolean knight_isabel_chat(struct monst *);

boolean
knight_home_here(void)
{
    return (boolean) (Role_if(PM_KNIGHT) && Is_qstart(&u.uz));
}

boolean
knight_marsh_maze_here(void)
{
    return (boolean) (Role_if(PM_KNIGHT) && In_quest(&u.uz)
                      && u.uz.dlevel >= 2 && u.uz.dlevel <= 4);
}

struct permonst *
knight_marsh_rndmonst(void)
{
    const short *list;
    int count, i, n = 0;
    short avail[8];

    if (!knight_marsh_maze_here())
        return (struct permonst *) 0;
    switch (u.uz.dlevel) {
    case 2:
        list = marsh_edge_mons;
        count = SIZE(marsh_edge_mons);
        break;
    case 3:
        list = deep_fen_mons;
        count = SIZE(deep_fen_mons);
        break;
    default:
        list = marsh_heart_mons;
        count = SIZE(marsh_heart_mons);
        break;
    }
    for (i = 0; i < count; i++) {
        if (!(svm.mvitals[list[i]].mvflags & G_GENOD))
            avail[n++] = list[i];
    }
    if (!n)
        return (struct permonst *) 0;
    return &mons[avail[rn2(n)]];
}

staticfn int
stall_at_gate(coordxy x, coordxy y)
{
    int i;

    for (i = 0; i < N_STALLS; i++)
        if (x == KX(stalls[i].gx) && y == stalls[i].gy)
            return i;
    return -1;
}

boolean
knight_is_stablemaster(struct monst *mtmp)
{
    return (boolean) (knight_home_here() && mtmp && !DEADMONSTER(mtmp)
                      && has_mgivenname(mtmp)
                      && !strcmp(MGIVENNAME(mtmp), "stablemaster"));
}

boolean
knight_is_guard(struct monst *mtmp)
{
    return (boolean) (knight_home_here() && mtmp && !DEADMONSTER(mtmp)
                      && mtmp->data == &mons[PM_WATCHMAN]);
}

boolean
knight_is_captain(struct monst *mtmp)
{
    return (boolean) (knight_home_here() && mtmp && !DEADMONSTER(mtmp)
                      && mtmp->data == &mons[PM_WATCH_CAPTAIN]
                      && has_mgivenname(mtmp)
                      && !strcmp(MGIVENNAME(mtmp), "Captain of the Guards"));
}

boolean
knight_is_isabel(struct monst *mtmp)
{
    return (boolean) (mtmp && mtmp->data == &mons[PM_PRINCESS]
                      && has_mgivenname(mtmp)
                      && !strcmp(MGIVENNAME(mtmp), "Princess Isabel"));
}

boolean
knight_is_king(struct monst *mtmp)
{
    return (boolean) (knight_home_here() && mtmp && !DEADMONSTER(mtmp)
                      && mtmp->data == &mons[PM_KING_CONSTANTINE]);
}

/* A landed blow from the hero. Called before her peaceful flag is
   forced back on. A blow while she is already angry restarts the
   #chat count and keeps the state saved from the first blow. */
staticfn void
knight_isabel_hero_struck(struct monst *mtmp)
{
    if (mtmp->mpeaceful)
        u.uevent.knight_isabel_was_follow = (mtmp->mtame != 0);
    u.uevent.knight_isabel_forgive = 0;
    /* setmangry leaves a tame Isabel peaceful. Only an untame
       Isabel turns hostile from the blow. */
    u.uevent.knight_isabel_struck = (mtmp->mtame == 0);
}

boolean
knight_isabel_unhurt(struct monst *mtmp)
{
    if (!knight_is_isabel(mtmp))
        return FALSE;
    /* Misses never get here. Monster blows run with mon_moving set
       and do not restart the #chat count. */
    if (!svc.context.mon_moving && !gm.m_using)
        knight_isabel_hero_struck(mtmp);
    if (mtmp->mhpmax < 200)
        mtmp->mhpmax = 200;
    mtmp->mhp = mtmp->mhpmax;
    mtmp->mpeaceful = 1;
    mtmp->mtrapped = 0;
    if (mtmp->mtame && has_edog(mtmp))
        EDOG(mtmp)->hungrytime = svm.moves + 5000L;
    return TRUE;
}

boolean
knight_holds_post(struct monst *mtmp)
{
    return (boolean) (knight_home_here() && mtmp && !DEADMONSTER(mtmp)
                      && mtmp->mpeaceful
                      && (knight_is_guard(mtmp) || knight_is_captain(mtmp)
                          || knight_is_king(mtmp)
                          || (knight_is_isabel(mtmp) && u.uevent.qcompleted)));
}

staticfn int
guard_at_post(coordxy x, coordxy y)
{
    int i;

    for (i = 0; i < N_GUARDS; i++)
        if (x == KX(guards[i].x) && y == guards[i].y)
            return i;
    return -1;
}

staticfn void
captain_step_aside(struct monst *mtmp)
{
    int i;

    if (mtmp->mx != KX(72) || mtmp->my != 20)
        return;
    for (i = 0; i < SIZE(captain_aside); i++) {
        coordxy nx = KX(captain_aside[i].x);
        coordxy ny = captain_aside[i].y;

        if (!MON_AT(nx, ny) && !u_at(nx, ny)) {
            rloc_to(mtmp, nx, ny);
            return;
        }
    }
}

staticfn struct monst *
find_stablemaster(void)
{
    struct monst *mtmp;

    for (mtmp = fmon; mtmp; mtmp = mtmp->nmon)
        if (knight_is_stablemaster(mtmp) && mtmp->mpeaceful)
            return mtmp;
    return (struct monst *) 0;
}

void
knight_home_setup(void)
{
    int i;

    if (!knight_home_here())
        return;
    for (i = 0; i < N_STALLS; i++) {
        struct monst *mtmp = m_at(KX(stalls[i].sx), stalls[i].sy);

        if (mtmp && !mtmp->mtame)
            (void) tamedog(mtmp, (struct obj *) 0, FALSE);
    }
}

staticfn struct monst *
knight_find_isabel(void)
{
    struct monst *mtmp;

    for (mtmp = fmon; mtmp; mtmp = mtmp->nmon)
        if (knight_is_isabel(mtmp) && !DEADMONSTER(mtmp))
            return mtmp;
    return (struct monst *) 0;
}

staticfn void
knight_open_treasury(void)
{
    struct obj *otmp;
    coordxy dx = KX(67), dy = 9;

    if (IS_DOOR(levl[dx][dy].typ)) {
        levl[dx][dy].doormask = D_ISOPEN;
        unblock_point(dx, dy);
        newsym(dx, dy);
    }
    for (otmp = fobj; otmp; otmp = otmp->nobj) {
        if (otmp->otyp == LAMP_OF_GODS_WORD) {
            otmp->spe = 1;
            otmp->bknown = otmp->known = otmp->dknown = 1;
        }
    }
}

staticfn void
knight_isabel_follow(struct monst *mtmp)
{
    mtmp->mstrategy &= ~STRAT_WAITMASK;
    mtmp->mpeaceful = 1;
    mtmp->mflee = 0;
    mtmp->mfleetim = 0;
    mtmp->mtame = 10;
    if (!has_edog(mtmp)) {
        newedog(mtmp);
        initedog(mtmp, TRUE);
    } else {
        initedog(mtmp, FALSE);
    }
    if (has_edog(mtmp)) {
        EDOG(mtmp)->hungrytime = svm.moves + 5000L;
        /* 0 means she follows and does not fetch. dog_invent and
           dog_goal must not pass that 0 to rn2(). */
        EDOG(mtmp)->apport = 0;
    }
    set_malign(mtmp);
}

/* The state she had before the blow: following, or peaceful and waiting
   so the rescue #chat and the King's scene still run as before. */
staticfn void
knight_isabel_calm(struct monst *mtmp)
{
    if (u.uevent.knight_isabel_was_follow) {
        knight_isabel_follow(mtmp);
        return;
    }
    mtmp->mpeaceful = 1;
    mtmp->mtame = 0;
    mtmp->mflee = 0;
    mtmp->mfleetim = 0;
    mtmp->mstrategy &= ~STRAT_WAITMASK;
    mtmp->mstrategy |= STRAT_WAITFORU;
    if (has_edog(mtmp))
        free_edog(mtmp);
    set_malign(mtmp);
}

staticfn boolean
knight_isabel_chat(struct monst *mtmp)
{
    if (!knight_is_isabel(mtmp) || DEADMONSTER(mtmp))
        return FALSE;
    /* The count lives on the hero, so it keeps climbing if he walks
       away between the three #chats. */
    if (!mtmp->mpeaceful) {
        if (!u.uevent.knight_isabel_struck)
            return FALSE;
        if (u.uevent.knight_isabel_forgive == 0) {
            verbalize("Hmph! Leave me be, %s. Thou hast struck me!",
                      svp.plname);
            u.uevent.knight_isabel_forgive = 1;
            return TRUE;
        }
        if (u.uevent.knight_isabel_forgive == 1) {
            verbalize("Thou wast confused, %s? ... I suppose the dragon's den would addle anyone.",
                      svp.plname);
            u.uevent.knight_isabel_forgive = 2;
            return TRUE;
        }
        verbalize("Oh, very well. I forgive thee, %s. But mind thy sword arm!",
                  svp.plname);
        u.uevent.knight_isabel_forgive = 0;
        u.uevent.knight_isabel_struck = 0;
        knight_isabel_calm(mtmp);
        return TRUE;
    }
    if (u.uevent.qcompleted && knight_home_here()) {
        if (flags.female) {
            verbalize("Thou art as a sister to me, %s. God keep thee.",
                      svp.plname);
            return TRUE;
        }
        if (u.uevent.knight_married) {
            switch (rn2(5)) {
            case 0:
                verbalize("My husband, %s! Come home safely to me.",
                          svp.plname);
                break;
            case 1:
                verbalize("Thou always trackest mud into the castle, %s.",
                          svp.plname);
                break;
            case 2:
                verbalize("Thou never writest, %s. Not one letter!",
                          svp.plname);
                break;
            case 3:
                verbalize("Father asketh when we shall give him grandchildren.");
                break;
            default:
                verbalize("I love thee, %s.", svp.plname);
                break;
            }
            return TRUE;
        }
        {
            char qbuf[BUFSZ];

            Sprintf(qbuf, "\"I loveth thee, %s. Wilt thou marry me?\"",
                    svp.plname);
            if (y_n(qbuf) == 'y') {
                u.uevent.knight_married = 1;
                verbalize("Then I am thine, and thou art mine! Let us tell my father.");
            }
        }
        return TRUE;
    }
    if (svq.quest_status.killed_nemesis && !u.uevent.qcompleted
        && !mtmp->mtame) {
        knight_isabel_follow(mtmp);
        verbalize("Thou hast slain the beast! Blessed be the Lord who sent thee. Wilt thou bring me home to my father?");
        return TRUE;
    }
    return FALSE;
}

/* While she is following, one of these may replace the ordinary
   dungeon exploration line. Other humanoid lines are left as they are. */
boolean
knight_isabel_follow_chat(struct monst *mtmp)
{
    if (!knight_is_isabel(mtmp) || !mtmp->mtame)
        return FALSE;
    switch (rn2(3)) {
    case 1:
        verbalize("Thou art braver than any knight in my father's court, %s.",
                  svp.plname);
        return TRUE;
    case 2:
        verbalize("Stay close, %s. I feel safer when thou art near.",
                  svp.plname);
        return TRUE;
    default:
        return FALSE;
    }
}

boolean
knight_king_chat(struct monst *mtmp)
{
    struct monst *isabel;

    if (!Role_if(PM_KNIGHT) || !mtmp || DEADMONSTER(mtmp) || !mtmp->mpeaceful)
        return FALSE;
    if (u.uevent.knight_married) {
        verbalize("Welcome, my son, husband of my daughter. Silene is ever thy home.");
        return TRUE;
    }
    if (u.uevent.qcompleted)
        return FALSE;
    if (svq.quest_status.killed_nemesis) {
        isabel = knight_find_isabel();
        if (!isabel) {
            verbalize("Where is my daughter, %s? I see her not. Bring her home to me.",
                      svp.plname);
            return TRUE;
        }
        u.uevent.qcompleted = 1;
        svq.quest_status.got_thanks = TRUE;
        u.uevent.lamp_given = 1;
        free_edog(isabel);
        isabel->isminion = 0;
        isabel->mpeaceful = 1;
        isabel->mstrategy |= STRAT_WAITFORU;
        knight_open_treasury();
        verbalize("My daughter is restored to me! The Lord hath heard my prayer and sent thee, %s. In my prayers I have sensed a great destiny for thee. Go into the treasury and take the great Lamp of God's Word; let it guide thee in the way thou must go.",
                  svp.plname);
        return TRUE;
    }
    if (svq.quest_status.got_quest) {
        verbalize("Isabel is yet in the dragon's keeping. Delay not, %s; the Lord go with thee.",
                  svp.plname);
        return TRUE;
    }
    return FALSE;
}

boolean
knight_home_chat(struct monst *mtmp)
{
    if (!mtmp || DEADMONSTER(mtmp))
        return FALSE;
    /* Isabel answers even while angry, so the three #chats can run. */
    if (knight_is_isabel(mtmp))
        return knight_isabel_chat(mtmp);
    if (!mtmp->mpeaceful)
        return FALSE;
    if (!knight_home_here())
        return FALSE;
    if (knight_is_king(mtmp))
        return knight_king_chat(mtmp);
    if (knight_is_stablemaster(mtmp)) {
        verbalize("Welcome, good knight, to the King's Stable. Every beast here is gentle and ready for the saddle.");
        return TRUE;
    }
    if (knight_is_guard(mtmp)) {
        int idx = guard_at_post(mtmp->mx, mtmp->my);

        verbalize("%s", guards[idx >= 0 ? idx : 1].line);
        return TRUE;
    }
    if (knight_is_captain(mtmp)) {
        if (u.ulevel < 14) {
            verbalize("Halt, %s. None pass to the marshes but knights proven in battle. Return when thou art stronger.",
                      svp.plname);
        } else {
            verbalize("Thou art proven, %s. Pass, and God speed thee.",
                      svp.plname);
            captain_step_aside(mtmp);
        }
        return TRUE;
    }
    return FALSE;
}

boolean
knight_treasury_sealed(coordxy x, coordxy y)
{
    return (boolean) (knight_home_here() && !u.uevent.qcompleted
                      && x == KX(67) && y == 9);
}

boolean
knight_stall_locked(coordxy x, coordxy y)
{
    int idx;

    if (!knight_home_here())
        return FALSE;
    idx = stall_at_gate(x, y);
    if (idx < 0)
        return FALSE;
    return (boolean) ((u.uevent.knight_stalls & (1U << idx)) == 0);
}

boolean
knight_stall_blocks(coordxy x, coordxy y)
{
    if (!knight_stall_locked(x, y) && !knight_treasury_sealed(x, y))
        return FALSE;
    pline("This door will not yield.");
    return TRUE;
}

boolean
knight_in_unpaid_stall(coordxy x, coordxy y)
{
    int i;

    if (!knight_home_here())
        return FALSE;
    for (i = 0; i < N_STALLS; i++)
        if ((u.uevent.knight_stalls & (1U << i)) == 0
            && x >= KX(stalls[i].x1) && x <= KX(stalls[i].x2)
            && y >= stalls[i].y1 && y <= stalls[i].y2)
            return TRUE;
    return FALSE;
}

boolean
knight_stall_open(coordxy x, coordxy y)
{
    int idx;
    struct monst *keeper;
    char qbuf[BUFSZ];

    if (!knight_stall_locked(x, y))
        return FALSE;
    idx = stall_at_gate(x, y);
    keeper = find_stablemaster();
    if (!keeper) {
        pline("This door will not yield.");
        return TRUE;
    }
    Sprintf(qbuf, "\"This %s is thine for %d pieces of gold. Wilt thou buy?\"",
            stalls[idx].steed, stalls[idx].price);
    if (y_n(qbuf) != 'y') {
        verbalize("As thou wilt. The stall shall wait for thee.");
        return TRUE;
    }
    if (money_cnt(gi.invent) < (long) stalls[idx].price) {
        verbalize("Thou hast not gold enough for this beast. Return when thy purse is fuller.");
        return TRUE;
    }
    (void) money2mon(keeper, (long) stalls[idx].price);
    u.uevent.knight_stalls |= (1U << idx);
    levl[x][y].doormask = D_ISOPEN;
    unblock_point(x, y);
    newsym(x, y);
    verbalize("Well chosen. The gate is open; take thy steed and ride in the Lord's service.");
    return TRUE;
}

staticfn int
knight_shop_kind(struct mkroom *sroom)
{
    if (!knight_home_here() || !sroom)
        return 0;
    if (sroom->lx == KX(5) && sroom->ly == 13
        && sroom->hx == KX(14) && sroom->hy == 16)
        return KNIGHT_SHOP_ARMOURY;
    if (sroom->lx == KX(62) && sroom->ly == 14
        && sroom->hx == KX(68) && sroom->hy == 16)
        return KNIGHT_SHOP_APOTHECARY;
    return 0;
}

staticfn int
knight_shk_kind(struct monst *shkp)
{
    int rno;

    if (!knight_home_here() || !shkp || !shkp->isshk)
        return 0;
    rno = ESHK(shkp)->shoproom - ROOMOFFSET;
    if (rno < 0 || rno >= svn.nroom)
        return 0;
    return knight_shop_kind(&svr.rooms[rno]);
}

boolean
knight_armoury_shk(struct monst *shkp)
{
    return (boolean) (knight_shk_kind(shkp) == KNIGHT_SHOP_ARMOURY);
}

boolean
knight_apothecary_shk(struct monst *shkp)
{
    return (boolean) (knight_shk_kind(shkp) == KNIGHT_SHOP_APOTHECARY);
}

boolean
knight_stock_shop(struct mkroom *sroom)
{
    int kind = knight_shop_kind(sroom);
    struct obj *otmp;
    coordxy sx, sy;

    if (kind == KNIGHT_SHOP_ARMOURY) {
        int slot = 0;

        for (sx = sroom->lx; sx < sroom->hx; sx++) {
            for (sy = sroom->ly; sy <= sroom->hy; sy++) {
                if (!IS_ROOM(levl[sx][sy].typ))
                    continue;
                switch (slot++) {
                case 0:
                case 1:
                    otmp = mksobj_at(CARROT, sx, sy, FALSE, FALSE);
                    if (otmp) {
                        otmp->quan = 10L;
                        otmp->owt = weight(otmp);
                    }
                    break;
                case 2:
                case 3:
                    otmp = mksobj_at(APPLE, sx, sy, FALSE, FALSE);
                    if (otmp) {
                        otmp->quan = 10L;
                        otmp->owt = weight(otmp);
                    }
                    break;
                case 4:
                    otmp = mksobj_at(LANCE, sx, sy, FALSE, FALSE);
                    if (otmp) {
                        bless(otmp);
                        otmp->spe = 2;
                    }
                    break;
                case 5:
                    (void) mksobj_at(SADDLE, sx, sy, FALSE, FALSE);
                    break;
                default:
                    (void) mksobj_at(ROLL_FROM(armoury_stock), sx, sy,
                                     TRUE, TRUE);
                    break;
                }
            }
        }
        return TRUE;
    }
    if (kind == KNIGHT_SHOP_APOTHECARY) {
        (void) mksobj_at(ANO_HEALING, KX(65), 15, FALSE, FALSE);
        (void) mksobj_at(ANO_HEALING, KX(66), 15, FALSE, FALSE);
        return TRUE;
    }
    return FALSE;
}

/* The outer pastures are the open ground that belongs to no room;
   every building and every part of the castle is a room on Kni-strt. */
boolean
knight_pasture_spot(coordxy x, coordxy y)
{
    return (boolean) (isok(x, y) && levl[x][y].typ == ROOM
                      && !*in_rooms(x, y, 0));
}

/* Pick the creature and pasture spot for a random spawn on the Knight
   home level. Returns NULL (and nothing spawns) if no spot will do. */
struct permonst *
knight_pasture_spawn(coord *cc)
{
    struct permonst *ptr = &mons[ROLL_FROM(pasture_mons)];
    struct monst fakemon;
    mmflags_nht gpflags = GP_CHECKSCARY | GP_AVOID_MONPOS;
    coordxy x, y;
    int pass, tryct;

    fakemon = cg.zeromonst;
    fakemon.data = ptr;
    for (tryct = 0; tryct < 50; tryct++) {
        x = rn1(COLNO - 1, 1);
        y = rn2(ROWNO);
        if (knight_pasture_spot(x, y)
            && (gi.in_mklev || !cansee(x, y))
            && goodpos(x, y, &fakemon, gpflags))
            goto found;
    }
    /* first pass skips spots in view, second allows them */
    for (pass = (gi.in_mklev || Blind) ? 1 : 0; pass < 2; pass++)
        for (x = 1; x < COLNO; x++)
            for (y = 0; y < ROWNO; y++)
                if (knight_pasture_spot(x, y)
                    && (pass || !cansee(x, y))
                    && goodpos(x, y, &fakemon, gpflags))
                    goto found;
    return (struct permonst *) 0;
 found:
    cc->x = x;
    cc->y = y;
    return ptr;
}
