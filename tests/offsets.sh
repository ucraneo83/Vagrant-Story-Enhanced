# Prints struct offsets as the game's own compiler lays them out
. ${VSE:-$HOME/VagrantStoryEnhanced}/tools/env.sh; cd ~/vs/rood-reverse
cat > /tmp/off.c <<'C'
#include "src/BATTLE/BATTLE.PRG/actor.h"
#include "src/BATTLE/BATTLE.PRG/actorPrivate.h"
#include "src/BATTLE/BATTLE.PRG/hitEntity.h"
#include "src/BATTLE/BATTLE.PRG/zone.h"
#include "src/BATTLE/BATTLE.PRG/mpdPrivate.h"
#include "src/BATTLE/BATTLE.PRG/charInit.h"
#define O(n,t,m) int n = (int)&((t*)0)->m;
#define Z(n,t) int n = sizeof(t);
O(actor_stats,Actor,stats) O(actor_tile,Actor,currentTile) O(actor_defeated,Actor,defeated) O(actor_drawn,Actor,weaponDrawn) O(actor_role,Actor,role) O(actor_ent,Actor,unk44) O(actor_id,Actor,id)
O(st_hp,vs_ActorStats,currentHP) O(st_maxhp,vs_ActorStats,maxHP) O(st_mp,vs_ActorStats,currentMP) O(st_risk,vs_ActorStats,risk) O(st_str,vs_ActorStats,strength) O(st_totstr,vs_ActorStats,totalStrength) O(st_int,vs_ActorStats,intelligence) O(st_agi,vs_ActorStats,agility) O(st_weapon,vs_ActorStats,weapon) O(st_shield,vs_ActorStats,shield) O(st_acc,vs_ActorStats,accessory) O(st_limbs,vs_ActorStats,limbs) O(st_status,vs_ActorStats,statuses) O(st_x957,vs_ActorStats,unk957) Z(sz_stats,vs_ActorStats) Z(sz_limb,vs_UiEquipment_limb)
O(rd_collision,MpdRoomSection,collisionMapSection) O(rd_tiles,MpdRoomSection,tileMap) O(rd_doors,MpdRoomSection,doorSection) O(rd_doorlen,MpdRoomSection,header.doorSectionLen) O(rd_tilelen,MpdRoomSection,header.tileMapLen)
O(zc_znd,ZoneContext,zndId) O(zc_map,ZoneContext,mapId) O(zc_nznd,ZoneContext,zndEnemyCount) O(zc_zndenemies,ZoneContext,zndEnemies) O(zc_nmpd,ZoneContext,mpdEnemyCount) O(zc_mpdenemies,ZoneContext,mpdEnemies)
Z(sz_charinit,vs_CharInitData) O(ci_weapon,vs_CharInitData,weapon) O(ci_shield,vs_CharInitData,shield) O(ci_acc,vs_CharInitData,accessory) O(ci_limbs,vs_CharInitData,limbs) Z(sz_limbinit,LimbInit)
O(he_actor,HitEntity,unk0.hit.targetActor) O(he_limb,HitEntity,unk0.hit.targetLimb) O(he_kind,HitEntity,kind) Z(sz_he,HitEntity)
#include "src/SLUS_010.40/action.h"
Z(sz_action,vs_Action) O(ac_id,vs_Action,id) O(ac_type,vs_Action,type) O(ac_cost,vs_Action,cost) O(ac_hp0,vs_Action,hitParams) int sz_hp = sizeof(((vs_Action*)0)->hitParams[0]);
C
mipsel-linux-gnu-nm --version >/dev/null; cpp -nostdinc -I include/psx -I src/include -I . -D LEGACY_GCC -D_LANGUAGE_C /tmp/off.c 2>/tmp/cpp.err | tools/old-gcc/2.7.2-psx/cc1 -G0 -O2 -quiet 2>/tmp/cc.err | awk '/^[a-z_A-Z0-9]+:$/{n=$1} /\.word/{print n,$2}' | tr '\n' ' '
head -5 /tmp/cpp.err /tmp/cc.err
echo; grep -rn "struct {" -A14 src/*/tilePosition.h src/*/*/tilePosition.h 2>/dev/null | head -20; grep -rln "} vs_TilePosition;\|} EntityBase;" src | while read f; do echo "== $f"; grep -nE -B28 "\} (vs_TilePosition|EntityBase);" $f; done
echo; grep -rn "getEntityBase(int" -A14 src/BATTLE/BATTLE.PRG/30DB0.c | head -24; grep -n "" src/SLUS_010.40/action.h | sed -n 1,70p; mipsel-linux-gnu-nm build/data/BATTLE/BATTLE.PRG.sym.elf | grep -iE "entit|actorPos"
