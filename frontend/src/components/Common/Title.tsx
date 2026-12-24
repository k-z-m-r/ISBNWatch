/** @file The browser tab's title. */

/** The props of `Title`. */
type TitleProps = {
  /** The page's name, such as "Books"; without one, the title is the app's. */
  title?: string;
};

/**
 * "<title> · ISBNWatch", or "ISBNWatch" without a title. React moves it into
 * `<head>` wherever it's rendered, and only one page renders it at a time.
 */
export function Title({ title }: TitleProps) {
  return <title>{title ? `${title} · ISBNWatch` : "ISBNWatch"}</title>;
}
