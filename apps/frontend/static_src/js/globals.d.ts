// Provided by Django's JavaScript translation catalog and the base template.
declare function gettext(message: string): string;
declare function ngettext(
  singular: string,
  plural: string,
  count: number,
): string;
declare function interpolate(
  format: string,
  values: (string | number)[],
): string;

interface Window {
  languageCode?: string;
}
