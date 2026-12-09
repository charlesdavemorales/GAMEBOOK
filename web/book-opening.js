// Local-only presentation. The server still decides votes and starts matches.
let current=null;
const make=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n};
const descriptions={scrabble:'Build connected words from your letter rack and use premium squares to earn points.',sungka:'Sow shells around the board and collect more shells in your home than your opponent.',tic_tac_toe:'Place three marks in a straight line before your opponent.',snakes_ladders:'Roll the dice, climb ladders and avoid snakes on your way to the finish.',battleship:'Search enemy waters and sink the hidden fleet before yours is discovered.',billiards:'Aim your cue, choose your shot power and pocket balls.',rock_paper_scissors:'Choose your move secretly and win rounds against your friends.',maze_runner:'Find a path through the maze and race to the finish.',chain_reaction:'Place orbs and trigger chain reactions to capture the board.',bomberman:'Move through the arena, place bombs and survive the explosions.',minesweeper:'Reveal safe squares and avoid hidden mines.',guess_drawing:'Draw the secret word while your friends try to guess it.',pacman:'Collect pellets while escaping the hungry Pac-Man chasers.',bookworm:'Connect letters to discover words and collect points.',pants:'Race to name a place, animal, name and thing for the random letter. Unique answers earn 10 points; duplicates earn 5.',hangman:'Guess the letters of a hidden word before running out of attempts.',stickman_fight:'Move, jump, attack and block in a simultaneous duel.',connect_four:'Drop discs and connect four in a row.'};
export function refreshExtractedBook(root){if(!['vote','join','return'].includes(current?.mode))return;const b=root.querySelector(`[data-book="${current.id}"]`);if(b){current.source=b;b.classList.add('book-extracted')}}
export function closeBook(restore=true){const a=current;if(!a)return;current=null;clearTimeout(a.timer);a.source?.classList.remove('book-extracted');a.dialog.close();a.dialog.remove();if(restore&&a.id){const b=document.querySelector(`[data-book="${a.id}"]`);if(b&&!b.disabled)b.focus({preventScroll:true});}}
// Both the book preview and the game/lobby return use a fresh, identical
// already-open book scene, rather than reversing a running opening animation.
export function returnBookToShelf({meta,source=null,color,ink}){
 const live=document.querySelector(`[data-book="${meta.id}"]`);
 return openBook({meta,source:live||source,color,ink,mode:'return'});
}
export function openBook({meta,source=null,color='#6d4f32',ink='#f5dfb4',mode='vote',vote}){
 closeBook(false);
 const rect=source?.querySelector('.book-spine')?.getBoundingClientRect();
 const dialog=make('dialog','book-dialog');dialog.setAttribute('aria-labelledby','open-book-title');dialog.classList.add(mode==='start'?'book-start':'book-vote');
 const stage=make('div','book-stage');stage.style.setProperty('--cover',color);stage.style.setProperty('--cover-ink',ink);
 const spread=make('div','opening-spread');const right=make('section','opening-page right-page');
 const rightContent=make('div','page-content');rightContent.append(make('div','page-kicker',mode==='start'?'STARTING THE MATCH':'FROM THE GAME LIBRARY'),make('h2','page-title',meta.name));rightContent.lastChild.id='open-book-title';
 rightContent.append(make('p','page-description',descriptions[meta.id]||'Play together with your friends.'));
 const status=make('div','page-status',mode==='start'?'Opening your game…':mode==='return'?'Returning to the shelf…':'Join this game’s private waiting room.');status.setAttribute('role','status');rightContent.append(status);right.append(rightContent,make('span','page-number','02'));
 const cover=make('div','turning-cover');const front=make('div','cover-front');front.setAttribute('aria-hidden','true');front.append(make('span','cover-imprint','GAMEBOOK'),make('span','cover-rule'),make('span','cover-icon',meta.icon),make('strong','cover-title',meta.name),make('span','cover-rule'),make('span','cover-imprint',meta.category.toUpperCase()));
 const left=make('div','opening-page cover-back');const leftContent=make('div','page-content left-content');leftContent.append(make('span','page-kicker','GAMEBOOK  /  '+meta.category.toUpperCase()),make('div','page-emblem',meta.icon),make('div','page-chapter','The game collection'),make('div','page-player-count',meta.min===meta.max?`${meta.min} players`:`${meta.min}–${meta.max} players`));left.append(leftContent,make('span','page-number','01'));cover.append(front,left);spread.append(right,cover);stage.append(spread);
 const controls=make('div','opening-controls');const done=make('button','opening-dismiss',mode==='start'?'Skip animation':'Return book to shelf');done.type='button';const dismiss=()=>mode==='start'?closeBook(false):mode==='return'?animateReturn():returnBookToShelf({meta,source:current?.source||source,color,ink});done.onclick=dismiss;controls.append(done);if(mode==='join'){const join=make('button','opening-dismiss','Join game lobby');join.type='button';join.onclick=async()=>{join.disabled=true;try{const result=await vote();if(result?.ok){closeBook(false)}else{status.textContent=result?.error||'Unable to join.';join.disabled=false}}catch{status.textContent='Unable to join.';join.disabled=false}};controls.prepend(join);}
 dialog.append(stage,controls);document.body.append(dialog);current={dialog,id:meta.id,source,timer:null,mode};const active=current;
 dialog.addEventListener('cancel',e=>{e.preventDefault();dismiss()});dialog.showModal();done.focus({preventScroll:true});
 const target=right.getBoundingClientRect();
 if(rect&&rect.width&&rect.height&&rect.bottom>0&&rect.top<innerHeight){
  stage.style.setProperty('--from-x',`${rect.left+rect.width/2-target.left-target.width/2}px`);
  stage.style.setProperty('--from-y',`${rect.top+rect.height/2-target.top-target.height/2}px`);
  stage.style.setProperty('--from-sx',`${Math.max(.08,rect.width/target.width)}`);
  stage.style.setProperty('--from-sy',`${Math.max(.2,rect.height/target.height)}`);
  source.classList.add('book-extracted');
 }else{stage.style.setProperty('--from-x','0px');stage.style.setProperty('--from-y','50px');stage.style.setProperty('--from-sx','.24');stage.style.setProperty('--from-sy','.76');}
 if(mode==='return'){stage.classList.add('book-already-open');return animateReturn();}
 stage.classList.add('book-animating');
 if(mode==='start'){active.timer=setTimeout(()=>{if(current===active)closeBook(false)},matchMedia('(prefers-reduced-motion: reduce)').matches?350:2100);return;}
 if(mode==='join')return;
}
export function animateReturn(){const a=current;if(!a)return Promise.resolve();if(a.closing)return a.closing;clearTimeout(a.timer);let stage=a.dialog.querySelector('.book-stage'),right=stage.querySelector('.right-page');const source=document.querySelector(`[data-book="${a.id}"]`)||a.source;const r=source?.getBoundingClientRect(),target=right.getBoundingClientRect();if(r&&r.width&&r.height&&target.width){stage.style.setProperty('--from-x',`${r.left+r.width/2-target.left-target.width/2}px`);stage.style.setProperty('--from-y',`${r.top+r.height/2-target.top-target.height/2}px`);stage.style.setProperty('--from-sx',`${r.width/target.width}`);stage.style.setProperty('--from-sy',`${r.height/target.height}`);source.classList.add('book-extracted');a.source=source}stage.classList.remove('book-animating','book-already-open');stage.classList.add('book-closing');a.dialog.classList.add('returning');a.dialog.querySelectorAll('button').forEach(b=>b.disabled=true);a.closing=new Promise(resolve=>setTimeout(()=>{if(current===a)closeBook(true);resolve()},matchMedia('(prefers-reduced-motion: reduce)').matches?40:1550));return a.closing}
