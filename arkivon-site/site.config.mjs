// The one place to change the brand, the domain, the contact details and test mode.
// After a change run: npm run build

// true  = the site shows a made-up business (testBusiness below) and a "test website" line.
// false = the site shows the real business (realBusiness below).
const useTestBusiness = true;

const realBusiness = {
  brand: 'Arkivon Group',
  titleName: 'Arkivon Group', // the name at the end of each page title; keep it short
  mark: ['Arkivon', 'Group'], // the name in the header: white part, gold part
  legalName: 'Arkivon Group Ltd',
  owner: 'Omar', // used in "Omar personally oversees every job"
  ownerFull: 'Managing Director Omar Alosh',
  base: 'Willesden', // leave empty to say nothing about where the office is
  email: 'info@arkivongroup.co.uk',
  whatsapp: '447754690740', // digits only, with 44
  whatsappShown: '07754 690740',
  instagram: 'arkivongroupltd',
  address: { street: '136 High Rd', town: 'London', postcode: 'NW10 2PJ' },
  formTo: 'info@arkivongroup.co.uk',
  // By law a limited company must show these on its website. They appear in the
  // footer once filled in.
  companyNumber: '',
  registeredOffice: '',
  vatNumber: '',
};

// Nothing here is real, except the email inbox on the test domain. NW99 is not a real
// postcode area, and 07700 900000 to 900999 are numbers Ofcom keeps free for made-up use.
const testBusiness = {
  brand: 'Daraa London Carpenter Expert',
  titleName: 'Daraa London',
  mark: ['Daraa London', 'Carpenter Expert'],
  legalName: 'Daraa London Carpenter Expert',
  owner: 'the owner',
  ownerFull: 'The owner',
  base: '',
  email: 'info@eaglebuildgroup.co.uk',
  whatsapp: '447700900123',
  whatsappShown: '07700 900123',
  instagram: '',
  address: { street: '12 Sample Street', town: 'London', postcode: 'NW99 9ZZ' },
  formTo: 'info@eaglebuildgroup.co.uk',
  companyNumber: '',
  registeredOffice: '',
  vatNumber: '',
};

export default {
  // TEST MODE. true = every page tells Google not to list it (noindex).
  // Set to false only when Omar says the site can go live on Google.
  noindex: true,

  domain: 'eaglebuildgroup.co.uk',

  useTestBusiness,
  ...(useTestBusiness ? testBusiness : realBusiness),

  // The address the contact form sends from. It must be a real mailbox on the site's
  // own domain, or the emails can go to spam.
  formFrom: 'info@eaglebuildgroup.co.uk',

  // Guide prices in the 3D house and on the service pages. The numbers are in
  // src/data/prices.mjs. Set to false to hide every price.
  showPrices: true,

  // The pictures are computer-made. Set to false once they are real job photos.
  illustrations: true,
};
