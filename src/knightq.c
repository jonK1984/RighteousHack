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

static const short armoury_stock[] = {
    SADDLE, LANCE, LONG_SWORD, PLATE_MAIL, RING_MAIL, HELMET, LARGE_SHIELD,
    GAUNTLETS_OF_DEXTERITY, GAUNTLETS_OF_POWER, GAUNTLETS_OF_FUMBLING,
    HIGH_BOOTS, CARROT, APPLE
};

staticfn int stall_at_gate(coordxy, coordxy);
staticfn struct monst *find_stablemaster(void);
staticfn int knight_shop_kind(struct mkroom *);
staticfn int knight_shk_kind(struct monst *);

boolean
knight_home_here(void)
{
    return (boolean) (Role_if(PM_KNIGHT) && Is_qstart(&u.uz));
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

boolean
knight_home_chat(struct monst *mtmp)
{
    if (!knight_is_stablemaster(mtmp) || !mtmp->mpeaceful)
        return FALSE;
    verbalize("Welcome, good knight, to the King's Stable. Every beast here is gentle and ready for the saddle.");
    return TRUE;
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
    if (!knight_stall_locked(x, y))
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
