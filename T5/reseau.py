from functools import cache
from collections.abc import Callable
from micrograd.engine import Value
from math import isclose

Score = Callable[[float, float], float]

def fabrique(a :float,b:float,c:float)->Score:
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
    result = [1 if e.data > 0 else 0 for e in calcul]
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
        self.a=Value(a)
        self.b=Value(b)
        self.c=Value(c)
    def __call__(self,x:float | Value,y:float | Value)->Value:
        return fabrique(self.a,self.b,self.c)(x,y)

    def parametres(self):
        return [self.a, self.b, self.c]

et = Neurone(*coefs_and)
assert table(et) == [0, 0, 0, 1]
n = Neurone(2, -1, 1)
assert n(3, 4).data == fabrique(2, -1, 1)(3, 4)

b= 1
c= -1

E44 = Neurone(2,-1,2)(3,4)
E44.backward()
print(E44.data)
for k in n.parametres():
    print(k.data, k.grad)
print('fin des tests de cette partie')
# Q2 – Effet du biais sur le score (étape 4.4)
# Si c augmente de 1, le score auglente de 2
# Pourquoi cette variation ne dépend-elle ni de x ni de y ? 
# n.c.grad vaut toujours 1 car avec f = score : df/dc = 1 = cte indep de x et y


# Q3 – Signaux pour (0, 1) avant apprentissage (étape 5.1)
# Gauche | score = 0.5*0 - 0.5*1 -0.1 = -0.7  | après ReLU = 0.0
# Droite | score = -0.5*0 + 0.5*1 -0.1 = 0.5 | après ReLU = 0.5

gauche = Neurone(0.5, -0.5, -0.1)
droite = Neurone(-0.5, 0.5, -0.1)
sortie = Neurone(0.5, 0.5, 0.1)

def reseau(x, y):
    g= gauche(x,y).relu()
    d= droite(x, y).relu()
    s= sortie(g,d)
    return s

assert isclose(reseau(0,0).data, 0.10)
# assert isclose(reseau(0,1).data, 0.35) => échoue
# assert isclose(reseau(1,0).data, 0.35) => échoue aussi
print(gauche(0,1).relu(), droite(0,1).relu(), sortie(gauche(0,1).relu(),droite(0,1).relu()))
# on obtiens 0.3 et non 0.35 (le deuxième cas est symétrique)
assert isclose(reseau(1,1).data, 0.10)