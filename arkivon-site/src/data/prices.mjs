// Guide prices for the 3D house and the service pages. Change a number here and both follow.
// Each number is the full amount a customer pays: materials, making, fitting and any VAT.
// The notes on the right say what other firms and price guides showed in web searches in
// December 2026. "Our estimate" means no guide gave a price for that exact piece.
export const PRICES = {
  // Fitted furniture, per metre along the wall
  wardrobe: 1750, //     London £1,320 to £2,400 a metre, up to £3,200 at the top end
  dressOpen: 1300, //    our estimate: the wardrobe price less the doors
  dressGlass: 2050, //   our estimate: the wardrobe price plus glass doors
  alcove: 950, //        a pair of units £1,800 to £4,000 in the UK, £2,800 to £5,500 in a London guide
  bookcase: 1000, //     our estimate: between an alcove unit and a wardrobe
  media: 1050, //        a whole media wall £2,000 to £5,000 in the UK
  eaves: 700, //         our estimate: low cupboards, under half the wardrobe price
  bench: 650, //         a bench with storage £800 to £1,500, or £2,450 made to measure
  vanity: 1250, //       ready-made fluted oak 1.2m £590 to £1,400; made to measure 0.6m £650 to £1,000 in 2023
  // Single pieces
  desk: 1400, //         our estimate: a small fitted piece in London is £600 to £2,000
  drawerIsland: 1600, // our estimate: eight drawers and a stone top
  boxing: 350, //        our estimate: about one day, with materials
  // Kitchen, per metre
  cabinets: 1350, //     £1,200 to £3,500 a metre with a worktop
  wallCabinets: 550, //  our estimate
  shelf: 120, //         our estimate: solid oak on hidden brackets
  island: 1500, //       our estimate: a base run with a finished back
  topOak: 320, //        £200 to £450 a metre fitted
  topQuartz: 480, //     £280 to £700 a metre fitted
  topStone: 700, //      better stone £700 to £1,000 a metre fitted
  // Stairs, one flight. Treads are per step
  spindles: 1900, //     oak handrail, 32 spindles and two posts about £1,500; range £450 to £2,500
  oakSlats: 2500, //     our estimate
  glass: 4300, //        £4,000 to £8,000
  treads: 125, //        a kit about £48 a step, plus £600 to £900 a flight for fitting
  treadsPaint: 45, //    our estimate: sanding and floor paint
  understairs: 2200, //  £1,200 to £2,500
  // Walls, floors and windows, per square metre
  panelHalf: 130, //     £60 to £100 painted, before the London extra of 20% to 30%
  panelFull: 125, //     £70 to £110 painted, before the London extra
  slats: 170, //         £100 to £180
  floorOak: 95, //       London £60 to £150
  floorHerring: 135, //  London £90 to £150, up to £240
  floorWalnut: 135, //   our estimate: the top of the oak range
  shutters: 330, //      £180 to £450, by material
  // Outside
  frontDoor: 2400, //    solid timber £1,200 to £3,500 fitted
  porch: 3200, //        a small canopy £800 to £2,000, average £4,500
};
export const WOOD_EXTRA = 1.2; // oak or walnut veneer in place of paint (our estimate)
export const FLUTED_EXTRA = 1.15; // fluted fronts in place of plain ones (our estimate)
export const LOW = 0.9, HIGH = 1.2; // the range shown around each price

const pounds = (n) => { const s = n < 1000 ? 10 : n < 10000 ? 50 : 100; return `£${(Math.round(n / s) * s).toLocaleString('en-GB')}`; };
export const range = (n) => `${pounds(n * LOW)} to ${pounds(n * HIGH)}`;
