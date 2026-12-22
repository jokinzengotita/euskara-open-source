# Localization in practice

## Tado CE · A button, a device and an ambiguous verb

The [Basque catalog](https://github.com/hiall-fyi/tado_ce/pull/435) covered all 839 strings in the beta.3 reference. The work included checking placeholders, links and line breaks and removing obsolete authentication keys.

During the [Spanish review](https://github.com/hiall-fyi/tado_ce/pull/437), the maintainer confirmed that 231 of 839 values changed. One instruction needed special care. “Reinicia el Bridge” could suggest a power cycle. The action required holding a physical button until the LED blinked.

The revised instruction reads “mantén pulsado el botón de reset del Bridge hasta que el LED parpadee”. It tells the user what to press and when to stop. We also agreed to use informal second-person forms for direct instructions so readers could distinguish them from descriptions of what the valve does.

[Reasoning](https://github.com/hiall-fyi/tado_ce/pull/437#issuecomment-7655351922) · [Maintainer response](https://github.com/hiall-fyi/tado_ce/pull/437#issuecomment-7655613369) · [Confirmation after the edit](https://github.com/hiall-fyi/tado_ce/pull/437#issuecomment-7656293487)

## Waste Collection Schedule · Keeping a language in the generation process

For version 3.0, the maintainers requested changes against the release branch. The [Basque contribution](https://github.com/mampfes/hacs_waste_collection_schedule/pull/8420) added a translation template, registered eu in the generator and supplied menu and settings labels. The [Spanish contribution](https://github.com/mampfes/hacs_waste_collection_schedule/pull/8418) followed the same release workflow.

Checks covered keys and placeholders against the 3.0 source and locale generation with a sample provider. This test covered one provider. Coverage across providers and release availability require separate verification.
