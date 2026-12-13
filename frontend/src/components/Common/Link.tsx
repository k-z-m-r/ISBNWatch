/** @file A router link styled as a Chakra link. */

import { Link as ChakraLink, type LinkProps } from "@chakra-ui/react";
import { createLink } from "@tanstack/react-router";

/** A Chakra link, for `createLink` to give the router's props. */
function ChakraAnchor(props: LinkProps) {
  return <ChakraLink {...props} />;
}

/** A link to a route, such as `<Link to="/books">`, taking Chakra's style props. */
export const Link = createLink(ChakraAnchor);
