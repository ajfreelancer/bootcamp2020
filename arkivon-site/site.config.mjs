// The one place to change the brand, the domain, the contact details and test mode.
// After a change run: npm run build

// 'trading' = the Daraa name, with a line on every page saying that Arkivon Group Ltd runs the site
//             and is responsible for the work. This is what the site uses now.
// 'real'    = the Arkivon Group name everywhere.
// 'test'    = a made-up business and a "test website" line.
const mode = 'trading';

const realBusiness = {
  brand: 'Arkivon Group',
  titleName: 'Arkivon Group', // the name at the end of each page title; keep it short
  mark: ['Arkivon', 'Group'], // the name in the header: white part, gold part
  legalName: 'Arkivon Group Ltd',
  owner: 'Omar', // used in "Omar personally oversees every job"
  ownerFull: 'Managing Director Omar Alosh',
  base: 'Willesden', // leave empty to say nothing about where the office is
  email: 'info@arkivongroup.co.uk',
  instagram: 'arkivongroupltd',
  address: { street: '136 High Rd', town: 'London', postcode: 'NW10 2PJ' },
  formTo: 'info@arkivongroup.co.uk',
  // By law a limited company must show these on its website. They appear in the
  // footer once filled in.
  companyNumber: '17080361', // as published on the company's own website
  registeredOffice: '',
  vatNumber: '',
};

// Nothing here is real, except the email inbox on the test domain. NW99 is not a real
// postcode area.
const testBusiness = {
  brand: 'Daraa London Carpenter Expert',
  titleName: 'Daraa London',
  mark: ['Daraa London', 'Carpenter Expert'],
  legalName: 'Daraa London Carpenter Expert',
  owner: 'the owner',
  ownerFull: 'The owner',
  base: '',
  email: 'info@eaglebuildgroup.co.uk',
  instagram: '',
  address: { street: '12 Sample Street', town: 'London', postcode: 'NW99 9ZZ' },
  formTo: 'info@eaglebuildgroup.co.uk',
  companyNumber: '',
  registeredOffice: '',
  vatNumber: '',
};

// The Daraa name for customers, with the real company behind it.
const tradingBusiness = {
  ...testBusiness,
  legalName: realBusiness.legalName,
  address: { ...realBusiness.address, street: '136 High Road' },
  companyNumber: realBusiness.companyNumber,
  registeredOffice: realBusiness.registeredOffice,
  vatNumber: realBusiness.vatNumber,
  runBy: `${testBusiness.brand} is a trading name of ${realBusiness.legalName}. ${realBusiness.legalName} gives the quote, does the work and is responsible for it.`,
};

export default {
  // TEST MODE. true = every page tells Google not to list it (noindex).
  // Set to false only when Omar says the site can go live on Google.
  // Turned off on 30 December 2026 at the owner's request.
  noindex: false,

  domain: 'eaglebuildgroup.co.uk',

  useTestBusiness: mode === 'test',
  ...{ trading: tradingBusiness, real: realBusiness, test: testBusiness }[mode],

  // Enquiries go to FORM_TO in the .env file, which stays out of GitHub. If that file is
  // missing, they go to formTo above.

  // The address the contact form sends from. It must be a real mailbox on the site's
  // own domain, or the emails can go to spam.
  formFrom: 'info@eaglebuildgroup.co.uk',

  // Every enquiry also leaves a copy here, in case the main inbox blocks or loses one.
  // Leave it empty to keep no copy.
  formCopy: 'info@eaglebuildgroup.co.uk',

  // Guide prices in the 3D house and on the service pages. The numbers are in
  // src/data/prices.mjs. Set to false to hide every price.
  showPrices: true,

  // The pictures are computer-made. Set to false once they are real job photos.
  illustrations: true,
};
