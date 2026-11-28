/* RighteousHack: the Knight quest home, King Constantine's castle in Silene.
   EDITLEVEL 20. Nothing here is saved; it reads the level as built. */

#include "hack.h"

static const short pasture_mons[] = { PM_NEWT, PM_GECKO, PM_IGUANA };

boolean
knight_home_here(void)
{
    return (boolean) (Role_if(PM_KNIGHT) && Is_qstart(&u.uz));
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
