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
        self.a=Value(a)
        self.b=Value(b)
        self.c=Value(c)
    def __call__(self,x:float | Value,y:float | Value)->Value:
        return self.a * x + self.b * y + self.c
    def parametres(self):
        return [self.a, self.b, self.c]

et = Neurone(*coefs_and)
def score_et(x, y):
    return et(x, y).data
assert table(score_et) == [0, 0, 0, 1]
n = Neurone(2, -1, 1)
assert n(3, 4).data == fabrique(2, -1, 1)(3, 4)

E44 = n(3,4)
E44.backward()
print(E44.data)
for k in n.parametres():
    print(k.data, k.grad)
print('fin des tests de cette partie')
# Q2 – Effet du biais sur le score (étape 4.4)
# Si c augmente de 1, le score auglente de 1
# Pourquoi cette variation ne dépend-elle ni de x ni de y ? 
# n.c.grad vaut toujours 1 car avec f = score : df/dc = 1 = cte indep de x et y


# Q3 – Signaux pour (0, 1) avant apprentissage (étape 5.1)
# Gauche | score = 0.6*0 - 0.6*1 -0.1 = -0.7  | après ReLU = 0.0
# Droite | score = -0.6*0 + 0.6*1 -0.1 = 0.5 | après ReLU = 0.5

gauche = Neurone(0.6, -0.6, -0.1)
droite = Neurone(-0.6, 0.6, -0.1)
sortie = Neurone(0.5, 0.5, 0.1)

def reseau(x, y)->Value:
    g= gauche(x,y).relu()
    d= droite(x, y).relu()
    s= sortie(g,d)
    return s

assert isclose(reseau(0,0).data, 0.10)
assert isclose(reseau(0,1).data, 0.35)
assert isclose(reseau(1,0).data, 0.35)
assert isclose(reseau(1,1).data, 0.10)


exemples = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)]

def perte()->Value:
    p=Value(0)
    for ex in exemples:
        result = reseau(ex[0],ex[1])
        p+= (ex[2] - result)**2
    return p

assert isclose(perte().data, 0.865) # tout est bon


p= perte()
p.backward()
print(sortie.c, sortie.c.grad)


def entraine(tours, pas):
    parametres = gauche.parametres() + droite.parametres() + sortie.parametres()
    assert len(parametres)==9
    for i in range(tours):
        for param in parametres:
            param.grad=0
        p=perte()
        p.backward()
        for param in parametres:
            param.data -= pas * param.grad


print("perte avant entrainement", perte().data)
entraine(100, 0)
print("perte après 1er entrainement", perte().data)
entraine(1, 0.05)
assert isclose(sortie.c.data, 0.21)
print("perte après 2e entrainement", perte().data)
entraine(99, 0.05)
print("perte après 3e entrainement", perte().data)
print("valeur sortie.c : ", sortie.c.data, " Son gradient : ", sortie.c.grad)


# Q4 – Pertes après 100 tours (étape 6.4)
# Pas de 0    | perte = 0.865
# Pas de 0,05 | perte = 8.154e-6
# Effet du pas nul sur les paramètres et la perte : aucun 


resultats=[]
for c in COUPLES:
    r = reseau(*c).data
    if r>=0.5:
        resultats.append(1)
    else: 
        resultats.append(0)
print("les résultats finaux sont : ", resultats)