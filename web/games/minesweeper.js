import {board,move,active,text} from '../app.js';
export function render(root,g,s){root.replaceChildren();text(root,'Reveal safe squares for +1 each. Hit a mine for −3. Highest score wins after all safe cells are revealed.');board(root,9,g.board.map(x=>({text:x===null?'':x===0?'·':x,color:x===null?null:x==='💣'?'#e98679':'#9aafbc',disabled:x!==null||!active(g)})),i=>move({cell:i}))}
