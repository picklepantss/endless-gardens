// Everywhere there is. A place is fetched when somebody is on the way to it.
export const PLACES = { street: () => import('./street.js'), shop: () => import('./shop.js'), garden: () => import('./garden.js'), maze: () => import('./maze.js'), borough: () => import('./borough.js'), archive: () => import('./archive.js'), valley: () => import('./valley.js'), tram: () => import('./tram.js'), palace: () => import('./palace.js'), sea: () => import('./sea.js'), home: () => import('./home.js') };
export const FIRST = { id: 'street', flags: {} };          // where a new game begins, and what is already true
export const LATER = new Set(['archive', 'valley', 'tram', 'palace', 'sea', 'home']);          // still being built: the way there says so, instead of leading nowhere
