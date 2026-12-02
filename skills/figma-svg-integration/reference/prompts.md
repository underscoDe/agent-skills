# Sample prompts

The skill triggers as soon as a Figma SVG is provided. These prompts make the intent explicit.

## Start an integration

```text
/figma-svg-integration @~/mockups/home.svg /
Build this home page. Do not commit anything.
```

## Add a page that looks like an existing one

```text
@~/mockups/recipe-2.svg follows the same structure as the /recipes/recipe-1 page.
Only add the data and the images, with no new component unless the mockup
introduces a new block (tell me before).
```

## Fix a specific gap

```text
On /recipes/recipe-1, the "Ingredients" section is 24 px taller than in the mockup
@~/mockups/recipe-1.svg. Compare this section alone (check.sh --region) and fix the gap.
```

## Responsive check only

```text
Run the figma-svg-integration responsive check on /recipes/recipe-1:
375, 768, 1024, 1280, overflows and contact sheet.
```

## Lay the foundations with the Figma MCP (if the quota allows)

```text
With the Figma MCP, get the variables of this frame: <Figma link>.
Map colors, typography and spacing to the project's tokens.
A single get_variable_defs call, then stop and show me the result.
```

## End of session

```text
Write the skill's final report: final gap, files, images and weight,
typos fixed, remaining TODOs, check results.
```
