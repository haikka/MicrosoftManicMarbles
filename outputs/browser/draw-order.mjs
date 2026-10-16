// Original423690 reprioritization retains position when the immediate neighbor
// already bounds the new key. On an actual move, insertion direction resolves ties.
export function nativePriorityChange(state,id,priority){
 priority>>>=0;const old=state.priorities.get(id);if(old===undefined)throw Error('Unknown native draw node');state.priorities.set(id,priority);if(old===priority)return;
 const order=state.order,index=order.indexOf(id),forward=old<priority;
 if(forward){if(index===order.length-1||priority<=state.priorities.get(order[index+1]))return;}
 else if(index===0||state.priorities.get(order[index-1])<=priority)return;
 order.splice(index,1);
 let target=index;
 if(forward){while(target<order.length&&state.priorities.get(order[target])<priority)target++;}
 else{target--;while(target>=0&&state.priorities.get(order[target])>priority)target--;target++;}
 order.splice(target,0,id);
}
