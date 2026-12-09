import {board,move,active,text,colors} from '../app.js';
export function render(root,g,s){root.replaceChildren();text(root,'Get three in a row.');board(root,3,g.board.map(x=>({text:x<0?'':['X','O'][x],color:x<0?null:colors[x],disabled:x>=0||!active(g)})),i=>move({cell:i}),330)}
