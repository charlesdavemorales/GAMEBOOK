from .common import Game,Error
from .scrabble_engine import Game as Scrabble,GameError,PREM,VALUES
class Engine(Game):
    def __init__(self,n,options=None):
        super().__init__(n); self._game=Scrabble(); self._tokens=[self._game.join(f'Player {i+1}') for i in range(n)]; self._game.start(self._game.players[0]); self.turn=self._game.turn
    def view(self,p):
        return {**super().view(p),**self._game.state(self._tokens[p]),'premium':{f'{r},{c}':v for (r,c),v in PREM.items()},'values':VALUES,'done':self.done,'winners':self.winners,'scores':self.scores}
    def move(self,p,d):
        g=self._game; q=g.players[p]; a=d.get('type')
        try:
            if a in ('play','check'):
                result=g.play(q,d.get('tiles'),a=='play')
                if not result['ok'] or a=='check': return result
            elif a=='pass': g.skip(q)
            elif a=='exchange': g.exchange(q,d.get('indices'))
            else: raise Error('Unknown Scrabble action.')
        except GameError as e: raise Error(str(e))
        self.turn=g.turn; self.scores=[x['score'] for x in g.players]
        if g.phase=='ended': self.finish()
