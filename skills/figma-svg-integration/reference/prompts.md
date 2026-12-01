# Prompts types

Le skill se déclenche dès qu'un SVG Figma est fourni. Ces prompts précisent l'intention.

## Démarrer une intégration

```text
/figma-svg-integration @~/maquettes/accueil.svg /
Intègre cette page d'accueil. Ne commite rien.
```

## Ajouter une page qui ressemble à une page existante

```text
@~/maquettes/recette-2.svg suit la même structure que la page /recettes/recette-1.
Ajoute seulement les données et les images, sans nouveau composant sauf si la maquette
introduit un bloc inédit (dis-le moi avant).
```

## Corriger un écart précis

```text
Sur /recettes/recette-1, la section « Ingrédients » est 24 px plus haute que dans la maquette
@~/maquettes/recette-1.svg. Compare cette section seule (check.sh --region) et corrige l'écart.
```

## Contrôle responsive seul

```text
Lance le contrôle responsive du skill figma-svg-integration sur /recettes/recette-1 :
375, 768, 1024, 1280, débordements et planche-contact.
```

## Poser les fondations avec le MCP Figma (si le quota le permet)

```text
Avec le MCP Figma, récupère les variables de ce frame : <lien Figma>.
Reporte couleurs, typographies et espacements dans les tokens du projet.
Un seul appel get_variable_defs, puis arrête-toi et montre-moi le résultat.
```

## Fin de session

```text
Fais le rapport de fin du skill : écart final, fichiers, images et poids,
coquilles corrigées, TODO restants, résultats des checks.
```
