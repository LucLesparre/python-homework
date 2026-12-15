from functools import cache
from collections.abc import Callable

Score = Callable[[float, float], float]

def fabrique(a :float,b:float,c:float):
    def score_affine(x:float,y:float)->float:
        return a*x + b*y +c
    return score_affine

COUPLES = [(0,0), 
           (0,1),
           (1,0), 
           (1,1)]

@cache
def table(score:Score)->list[int]:
    calcul = [score(*e) for e in COUPLES]
    result = [1 if e > 0 else 0 for e in calcul]
    return result

coefs_and = (1, 1, -1)


"""
# Q1 – XOR avec un seul score affine et un seuil (étape 2)
# Possible ou impossible ? ... impossible
# Justification valable pour tous les coefficients réels ...
# Non car score est une droite et il ne peut pas changer de signe 2 fois.```

## Étape 3 – De la fonction à l’objet · 15 min

Bientôt, nous voudrons modifier les réglages après chaque essai. Rangeons-les dans les attributs d’un objet. Comment garder l’appel `score(x, y)` dans `table` ?
Nous pouvons garder en mémoire en ajoutant un @cache en décorateur
### Pourquoi écrire `__call__` ?
Quand vous écrivez `len(serpent)`, Python fait appel à la méthode `__len__`. Pour les parenthèses, la méthode s’appelle `__call__`. Voici un exemple à essayer dans la console Python.

"""

class Neurone():
    def __init__(self, a:float, b:float, c:float)->None:
        self.a=a
        self.b=b
        self.c=c
    def __call__(self,x:float,y:float)->float:
        return fabrique(self.a,self.b,self.c)(x,y)

et = Neurone(*coefs_and)
assert table(et) == [0, 0, 0, 1]
n = Neurone(2, -1, 1)
assert n(3, 4) == fabrique(2, -1, 1)(3, 4)


