// Manual fixtures with stationary actors: run their contact walks, then flight.
// Production World.updatePlayer dispatches these contacts before integration.
export function advanceProjectiles(world){
 for(const p of world.players)if(p.alive&&!p.falling)world.projectileContacts(p);
 world.updateProjectiles();
}
