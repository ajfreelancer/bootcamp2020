// The one place to change the brand, the domain, the contact details and test mode.
// After a change run: npm run build

export default {
  // TEST MODE. true = every page tells Google not to list it (noindex).
  // Set to false only when Omar says the site can go live on Google.
  noindex: true,

  // Brand and domain
  brand: 'Arkivon Group',
  legalName: 'Arkivon Group Ltd',
  domain: 'eaglebuildgroup.co.uk',

  // Contact details shown on the site
  email: 'info@arkivongroup.co.uk',
  whatsapp: '447754690740', // digits only, with 44
  whatsappShown: '07754 690740',
  instagram: 'arkivongroupltd',
  address: { street: '136 High Rd', town: 'London', postcode: 'NW10 2PJ' },

  // Where the contact form sends enquiries, and the address it sends from.
  // The sender must be on the site's own domain, or the emails can go to spam.
  formTo: 'info@arkivongroup.co.uk',
  formFrom: 'website@eaglebuildgroup.co.uk',

  // By law a limited company must show these on its website. They appear in the
  // footer once filled in.
  companyNumber: '',
  registeredOffice: '',
  vatNumber: '',

  // The pictures are computer-made. Set to false once they are real job photos.
  illustrations: true,
};
