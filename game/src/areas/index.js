// Every place there is, and how to fetch it.
export const PLACES = {
  garden: () => import('./garden.js')
};
// where a new game begins, and what is already true when it does
export const FIRST = { id: 'garden', flags: { knocker: 1 } };
