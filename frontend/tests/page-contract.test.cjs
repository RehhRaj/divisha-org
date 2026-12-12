const {test}=require('node:test');
const assert=require('node:assert/strict');
const {isPublishedPage}=require('../lib/page-contract.ts');
const landing={page_type:'platform_landing',title:'Divisha',description:'Test',pricing:'',links:[{label:'Restaurant',href:'https://restau.divisha.org/'}]};
const tenant={title:'Tenant',description:'Test',site_name:'Tenant',template:'restaurant-classic',business_type:'restau',hours:'',contact:'',design:'',story_image_url:'',favicon_url:null,hero_image_url:null,whatsapp_url:null,offerings:[{name:'Menu',detail:'',image_url:''}],presentation:null,navigation:null};
test('valid landing',()=>assert.equal(isPublishedPage(landing),true));
test('valid tenant',()=>assert.equal(isPublishedPage(tenant),true));
test('invalid root',()=>assert.equal(isPublishedPage(null),false));
test('invalid offerings',()=>assert.equal(isPublishedPage({...tenant,offerings:'bad'}),false));
test('unsafe link',()=>assert.equal(isPublishedPage({...landing,links:[{label:'bad',href:'javascript:alert(1)'}]}),false));
test('unsafe image',()=>assert.equal(isPublishedPage({...tenant,hero_image_url:'http://example.org/a'}),false));
test('unknown landing type',()=>assert.equal(isPublishedPage({...landing,page_type:'unknown'}),false));

test('local HTTP disabled by default',()=>assert.equal(isPublishedPage({...landing,links:[{label:'Local',href:'http://restau.localhost:3000/'}]}),false));


test('local HTTP allowed for explicitly configured development domain', () => {
  assert.equal(
    isPublishedPage(
      {
        ...landing,
        links: [
          {
            label: 'Local',
            href: 'http://restau.dev.test:3000/',
          },
        ],
      },
      true,
      'dev.test'
    ),
    true
  );
});

test('local URL credentials rejected',()=>assert.equal(isPublishedPage({...landing,links:[{label:'Local',href:'http://user:pass@restau.localhost:3000/'}]},true),false));
test('unsafe navigation rejected',()=>assert.equal(isPublishedPage({...tenant,navigation:{style:'quick-order',announcement:'',logo_url:null,mobile_bottom_bar:false,links:[{label:'Bad',href:'javascript:alert(1)'}]}}),false));

// ============================================================
// R6.6.3 - Local HTTP URL security regression tests
// ============================================================

function landingWithLink(href) {
  return {
    ...landing,
    links: [
      {
        label: 'Development link',
        href,
      },
    ],
  };
}

const approvedLocalLinks = [
  ['localhost', 'http://localhost:3000/'],
  ['business subdomain', 'http://restau.localhost:3000/'],
  ['tenant subdomain', 'http://jeetu-restau.localhost:3000/'],
];

for (const [name, href] of approvedLocalLinks) {
  test(`local HTTP: accepts ${name}`, () => {
    assert.equal(
      isPublishedPage(landingWithLink(href), true),
      true
    );
  });
}

const unapprovedLocalLinks = [
  ['external domain', 'http://example.org/'],
  ['localhost prefix spoofing', 'http://localhost.example.org/'],
  ['localhost suffix spoofing', 'http://fake-localhost/'],
  ['nested external domain', 'http://restau.localhost.example.org/'],
  ['unapproved private IP', 'http://192.168.1.10:3000/'],
];

for (const [name, href] of unapprovedLocalLinks) {
  test(`local HTTP: rejects ${name}`, () => {
    assert.equal(
      isPublishedPage(landingWithLink(href), true),
      false
    );
  });
}

test('local HTTP: external HTTPS remains valid', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink('https://example.org/'),
      true
    ),
    true
  );
});

test('local HTTP: hosted mode rejects localhost', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink('http://localhost:3000/'),
      false
    ),
    false
  );
});


// ============================================================
// R6.6.3 - Custom development domain and hostname boundaries
// ============================================================

const customDomainCases = [
  [
    'accepts configured root domain',
    'http://dev.test:3000/',
    true,
  ],
  [
    'accepts configured business subdomain',
    'http://restau.dev.test:3000/',
    true,
  ],
  [
    'accepts configured tenant subdomain',
    'http://jeetu-restau.dev.test:3000/',
    true,
  ],
  [
    'accepts uppercase URL hostname',
    'http://RESTAU.DEV.TEST:3000/',
    true,
  ],
  [
    'rejects default localhost domain',
    'http://localhost:3000/',
    false,
  ],
  [
    'rejects default localhost subdomain',
    'http://restau.localhost:3000/',
    false,
  ],
  [
    'rejects unrelated test domain',
    'http://restau.other.test:3000/',
    false,
  ],
  [
    'rejects prefix spoofing',
    'http://dev.test.example.org/',
    false,
  ],
  [
    'rejects suffix spoofing',
    'http://fake-dev.test/',
    false,
  ],
  [
    'rejects nested external domain',
    'http://restau.dev.test.example.org/',
    false,
  ],
  [
    'rejects URL credentials',
    'http://user:password@dev.test/',
    false,
  ],
  [
    'rejects malformed hostname',
    'http://restau..dev.test/',
    false,
  ],
  [
    'rejects trailing hostname dot',
    'http://dev.test./',
    false,
  ],
  [
    'rejects underscore in hostname',
    'http://restau_site.dev.test/',
    false,
  ],
  [
    'rejects invalid port',
    'http://dev.test:65536/',
    false,
  ],
  [
    'rejects leading hostname hyphen',
    'http://-restau.dev.test/',
    false,
  ],
];

for (const [name, href, expected] of customDomainCases) {
  test(`custom local domain: ${name}`, () => {
    assert.equal(
      isPublishedPage(
        landingWithLink(href),
        true,
        'dev.test'
      ),
      expected
    );
  });
}

test('custom local domain: rejected without explicit configuration', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink('http://restau.dev.test:3000/'),
      true
    ),
    false
  );
});

test('custom local domain: rejected in hosted mode', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink('http://restau.dev.test:3000/'),
      false,
      'dev.test'
    ),
    false
  );
});

test('custom local domain: external HTTPS remains valid', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink('https://example.org/'),
      true,
      'dev.test'
    ),
    true
  );
});

// ============================================================
// R6.6.3 - Strict local HTTP URL authority validation
// ============================================================

const malformedLocalAuthorities = [
  [
    'extra authority slash',
    'http:///localhost/',
  ],
  [
    'percent-encoded hostname',
    'http://%6cocalhost/',
  ],
  [
    'empty port',
    'http://localhost:/',
  ],
  [
    'zero port',
    'http://localhost:0/',
  ],
  [
    'empty user information',
    'http://@localhost/',
  ],
];

for (const [name, href] of malformedLocalAuthorities) {
  test(`local HTTP authority: rejects ${name}`, () => {
    assert.equal(
      isPublishedPage(
        landingWithLink(href),
        true
      ),
      false
    );
  });
}

test('local HTTP authority: accepts valid explicit port', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink('http://localhost:3000/'),
      true
    ),
    true
  );
});

test('local HTTP authority: accepts valid path and query', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink(
        'http://restau.localhost:3000/menu?category=food'
      ),
      true
    ),
    true
  );
});

test('local HTTP authority: accepts URL without explicit port', () => {
  assert.equal(
    isPublishedPage(
      landingWithLink('http://localhost/'),
      true
    ),
    true
  );
});


// ============================================================
// R6.6.5 Step 6D.2 — HTTPS URL authority security
// ============================================================

{
  const httpsAuthorityCases = [
    // Malformed or ambiguous authorities.
    ["extra slash", "https:///example.org/", false],
    ["encoded hostname", "https://%65xample.org/", false],
    ["empty credentials", "https://@example.org/", false],
    ["empty port", "https://example.org:/", false],
    ["port zero", "https://example.org:0/", false],
    ["invalid hostname", "https://-example.org/", false],
    ["invalid DNS label", "https://example..org/", false],

    // Existing credential protection.
    [
      "explicit credentials",
      "https://user:pass@example.org/",
      false,
    ],

    // Preserve valid HTTPS functionality.
    ["valid HTTPS", "https://example.org/", true],
    [
      "valid image path",
      "https://example.org/image.png",
      true,
    ],
    [
      "valid custom port",
      "https://example.org:8443/",
      true,
    ],
    [
      "valid query",
      "https://example.org/?id=123",
      true,
    ],
    [
      "valid fragment",
      "https://example.org/#about",
      true,
    ],
    [
      "valid encoded path",
      "https://example.org/my%20image.png",
      true,
    ],
  ];

  for (const [name, href, expected] of httpsAuthorityCases) {
    test(`HTTPS authority: ${name}`, () => {
      const page = {
        page_type: "platform_landing",
        title: "Synthetic test landing",
        description: "HTTPS authority regression",
        pricing: "",
        links: [
          {
            label: "Test link",
            href,
          },
        ],
      };

      assert.equal(isPublishedPage(page), expected);
    });
  }
}


// ============================================================
// R6.6.5 Step 6D.2D — HTTPS compatibility and image fields
// ============================================================

{
  const compatibilityCases = [
    ["IPv4", "https://192.0.2.10/image.png", true],
    ["IPv6", "https://[2001:db8::1]/image.png", true],
    [
      "IPv6 custom port",
      "https://[2001:db8::1]:8443/",
      true,
    ],
    [
      "internationalized hostname",
      "https://bücher.example/",
      true,
    ],
    [
      "punycode hostname",
      "https://xn--bcher-kva.example/",
      true,
    ],
    ["uppercase HTTPS", "HTTPS://EXAMPLE.ORG/", true],
    [
      "signed image URL",
      "https://example.org/image.png?token=synthetic%2Bvalue",
      true,
    ],
    ["invalid IPv6", "https://[2001:db8:::1]/", false],
    ["trailing dot", "https://example.org./", false],
    ["invalid port", "https://example.org:65536/", false],
  ];

  for (const [name, href, expected] of compatibilityCases) {
    test(`HTTPS compatibility: ${name}`, () => {
      const page = {
        page_type: "platform_landing",
        title: "Synthetic landing",
        description: "HTTPS compatibility regression",
        pricing: "",
        links: [{ label: "Test link", href }],
      };

      assert.equal(isPublishedPage(page), expected);
    });
  }

  function httpsImageTenantFixture() {
    return {
      title: "Synthetic tenant",
      description: "Image validation regression",
      site_name: "Synthetic tenant",
      template: "restaurant-classic",
      business_type: "restau",
      hours: "",
      contact: "",
      design: "",
      story_image_url: null,
      favicon_url: null,
      hero_image_url: null,
      whatsapp_url: null,
      offerings: [
        {
          name: "Synthetic offering",
          detail: "",
          image_url: null,
        },
      ],
      presentation: null,
      navigation: {
        style: "",
        announcement: "",
        logo_url: null,
        mobile_bottom_bar: false,
        links: [],
      },
    };
  }

  test("HTTPS image fields: valid baseline tenant", () => {
    assert.equal(
      isPublishedPage(httpsImageTenantFixture()),
      true
    );
  });

  const imageFields = [
    ["favicon_url", (p, v) => p.favicon_url = v],
    ["hero_image_url", (p, v) => p.hero_image_url = v],
    ["story_image_url", (p, v) => p.story_image_url = v],
    [
      "navigation.logo_url",
      (p, v) => p.navigation.logo_url = v,
    ],
    [
      "offerings[].image_url",
      (p, v) => p.offerings[0].image_url = v,
    ],
  ];

  const imageCases = [
    [
      "valid HTTPS",
      "https://example.org/image.png",
      true,
    ],
    [
      "encoded path",
      "https://example.org/my%20image.png",
      true,
    ],
    ["null", null, true],
    ["empty string", "", true],
    ["extra slash", "https:///example.org/", false],
    ["encoded hostname", "https://%65xample.org/", false],
    ["empty credentials", "https://@example.org/", false],
    ["empty port", "https://example.org:/", false],
    ["port zero", "https://example.org:0/", false],
    ["invalid hostname", "https://-example.org/", false],
    ["invalid DNS label", "https://example..org/", false],
    [
      "HTTP image",
      "http://example.org/image.png",
      false,
    ],
    [
      "local HTTP image",
      "http://localhost/image.png",
      false,
    ],
    ["unsafe scheme", "javascript:void(0)", false],
  ];

  for (const [field, assign] of imageFields) {
    for (const [name, value, expected] of imageCases) {
      test(`HTTPS image: ${field} — ${name}`, () => {
        const page = httpsImageTenantFixture();

        assign(page, value);

        assert.equal(
          isPublishedPage(page),
          expected,
          "Hosted URL policy"
        );

        assert.equal(
          isPublishedPage(page, true, "localhost"),
          expected,
          "Localhost URL policy"
        );
      });
    }
  }
}


// ------------------------------------------------------------
// WhatsApp and navigation URL contract regression tests.
// R6.6.5 Step 6D.3C
// ------------------------------------------------------------

{
    const test = require("node:test");
    const assert = require("node:assert/strict");
    const { isPublishedPage } = require("../lib/page-contract.ts");

    function createTenantFixture() {
        return {
            title: "Test website",
            description: "Test description",
            site_name: "Test tenant",
            template: "restaurant-classic",
            business_type: "restau",
            hours: "",
            contact: "",
            design: "",
            story_image_url: null,
            favicon_url: null,
            hero_image_url: null,
            whatsapp_url: null,
            offerings: [],
            presentation: null,
            navigation: {
                style: "quick-order",
                announcement: "",
                logo_url: null,
                mobile_bottom_bar: true,
                links: [
                    {
                        label: "Home",
                        href: "#home"
                    }
                ]
            }
        };
    }

    const whatsappCases = [
        ["null", null, true],
        ["valid number", "https://wa.me/919876543210", true],
        ["empty string", "", false],
        ["HTTP URL", "http://wa.me/919876543210", false],
        ["external hostname", "https://example.org/123", false],
        ["spoofed hostname", "https://wa.me.example.org/123", false],
        ["credentials", "https://user@wa.me/123", false],
        ["query string", "https://wa.me/123?text=test", false],
        ["fragment", "https://wa.me/123#test", false],
        ["trailing slash", "https://wa.me/123/", false],
        ["trailing newline", "https://wa.me/123\n", false],
        ["trailing carriage return", "https://wa.me/123\r", false],
        ["trailing tab", "https://wa.me/123\t", false],
        ["numeric value", 123, false]
    ];

    const navigationCases = [
        ["home", "#home", true],
        ["offerings", "#offerings", true],
        ["about", "#about", true],
        ["contact", "#contact", true],
        ["hours", "#hours", true],
        ["unknown anchor", "#unknown", false],
        ["external URL", "https://example.org/", false],
        ["protocol-relative URL", "//example.org/", false],
        ["javascript URL", "javascript:alert(1)", false],
        ["trailing newline", "#home\n", false],
        ["trailing carriage return", "#home\r", false],
        ["trailing tab", "#home\t", false],
        ["encoded anchor", "#%68ome", false],
        ["empty string", "", false],
        ["null value", null, false]
    ];

    for (const [name, value, expected] of whatsappCases) {
        test(`WhatsApp contract: ${name}`, () => {
            const page = createTenantFixture();
            page.whatsapp_url = value;

            assert.equal(isPublishedPage(page), expected);

            assert.equal(
                isPublishedPage(page, true, "dev.test"),
                expected
            );
        });
    }

    for (const [name, value, expected] of navigationCases) {
        test(`Navigation contract: ${name}`, () => {
            const page = createTenantFixture();
            page.navigation.links[0].href = value;

            assert.equal(isPublishedPage(page), expected);

            assert.equal(
                isPublishedPage(page, true, "dev.test"),
                expected
            );
        });
    }
}
