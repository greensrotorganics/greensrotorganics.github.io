# GreenSrot Organics - Gobar Feedstock Aggregator

A responsive, mobile-first static frontend for a gobar feedstock aggregator/supplier marketplace.

## Features

- ✅ Complete responsive design (mobile, tablet, desktop)
- ✅ Supplier registration with form validation
- ✅ Inventory browsing with filtering
- ✅ Buyer quote requests
- ✅ Admin dashboard for leads management
- ✅ Offline capability with mock data
- ✅ Form submission queue for offline mode
- ✅ Clean, earthy design with brand colors
- ✅ Accessibility features
- ✅ SEO optimized with structured data

## File Structure

```

greensrot-organics/
├──assets/                    # Images and icons
│├── logo.png              # Business logo (placeholder)
│├── hero-bg.jpg           # Hero background (placeholder)
│└── placeholder.jpg       # Generic placeholder image
├──css/
│└── style.css             # Main stylesheet with CSS variables
├──js/
│├── api.js               # API client with mock mode
│├── app.js               # Core application logic
│├── supplier.js          # Supplier form handling
│└── inventory.js         # Inventory page logic
├──index.html               # Home page
├──supplier.html            # Supplier registration
├──inventory.html           # Inventory browsing
├──buyer.html              # Buyer quote request
├──dashboard.html           # Admin dashboard
├──thankyou.html           # Success page
├──404.html                # 404 error page
├──service-worker.js       # Progressive Web App support (optional)
└──README.md               # This file

```

## Configuration

### Quick Setup

1. **Replace Variables**: Open `/js/api.js` and update the `CONFIG` object at the top:

```javascript
const CONFIG = {
    BUSINESS_NAME: 'GreenSrot Organics',
    BUSINESS_TAGLINE: 'Gaon ka reliable feedstock aggregator',
    PRIMARY_EMAIL: 'greensrot.organics@gmail.com',
    CONTACT_PHONE: '+91-XXXXXXXXXX',
    API_BASE: 'https://abcd.pythonanywhere.com',
    LOGO_PLACEHOLDER: 'assets/logo.png',
    ADMIN_TOKEN: null,
    MOCK_MODE: false,  // Set to true for offline development
    // ... rest of config
};
```

1. Add Logo: Replace assets/logo.png with your business logo (recommended size: 200x200px)
2. Update Images: Replace placeholder images in assets/ folder with your own:
   · hero-bg.jpg - Hero section background
   · placeholder.jpg - Generic placeholder images

API Endpoints Configuration

The frontend expects the following API endpoints:

```
POST   /suppliers      - Register new supplier
GET    /inventory      - List inventory with pagination
POST   /quotes         - Submit quote request
GET    /admin/leads    - Get supplier leads (requires auth)
GET    /admin/quotes   - Get quote requests (requires auth)
```

Running Locally

Option 1: Simple File Server

1. Place all files in a folder
2. Open index.html in a web browser
3. For mock mode, edit /js/api.js and set MOCK_MODE: true

Option 2: Local Development Server

```bash
# Using Python 3
python3 -m http.server 8000

# Using Node.js with http-server
npx http-server
```

Then visit http://localhost:8000

Testing Mock Mode

1. Open /js/api.js
2. Set MOCK_MODE: true in the CONFIG object
3. Refresh any page
4. All API calls will return mock data
5. Form submissions will simulate success

Deployment

GitHub Pages

1. Create a new repository on GitHub
2. Push all files to the repository
3. Go to Repository Settings → Pages
4. Select branch: main or gh-pages
5. Select folder: / (root)
6. Save and wait for deployment

Your site will be available at: https://[username].github.io/[repository-name]

Netlify

1. Drag and drop the folder to Netlify
2. Or connect your GitHub repository
3. Netlify will automatically deploy

Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

API Integration Notes

Authentication

The dashboard requires an admin token. To set it:

1. Go to /dashboard.html
2. Enter the admin token in the input field
3. Click "Save Token"
4. The token will be stored in localStorage

Offline Support

· Form submissions are queued locally when offline
· Automatically retries when connection is restored
· Mock data available for development
· Service Worker for asset caching (optional)

Form Validation

All forms include:

· Required field validation
· Phone number validation (Indian format)
· Email validation
· Number range validation
· Real-time feedback

Customization

Colors

Edit CSS variables in /css/style.css:

```css
:root {
    --color-primary: #2E7D32;       /* Main brand color */
    --color-primary-dark: #1B5E20;  /* Darker shade */
    --color-primary-light: #4CAF50; /* Lighter shade */
    --color-secondary: #8BC34A;     /* Secondary color */
    --color-accent: #FF9800;        /* Accent color */
    /* ... */
}
```

Fonts

Change the font variables in /css/style.css:

```css
:root {
    --font-primary: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    --font-heading: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
}
```

Content

Update the following in each HTML file:

· Business name and tagline
· Contact information
· FAQ content
· Feature descriptions
· Testimonials (if any)

Browser Support

· Chrome 60+
· Firefox 55+
· Safari 11+
· Edge 79+
· Mobile browsers (iOS Safari, Chrome for Android)

Performance

· Minified CSS (consider minifying for production)
· Lazy loading for images (implement as needed)
· Service Worker for caching (optional)
· Optimized image sizes

Security Notes

· No sensitive data stored in localStorage except admin token
· Form submissions use HTTPS (when API is available)
· Input sanitization on client side
· Rate limiting on form submission buttons

Backend Requirements

Share these specifications with your backend team:

Required Endpoints

```
POST /suppliers
Request body:
{
  "name": "string",
  "phone": "string",
  "location": "string",
  "daily_capacity_kg": number,
  "transport": boolean,
  "remarks": "string" (optional)
}

GET /inventory
Query parameters:
- page: number
- limit: number
- location: string (optional)
- quality: string (optional)
- min_qty: number (optional)
- max_qty: number (optional)

POST /quotes
Request body:
{
  "buyer_name": "string",
  "company": "string" (optional),
  "email": "string",
  "phone": "string",
  "required_qty_kg": number,
  "delivery_date": "string" (YYYY-MM-DD),
  "notes": "string" (optional)
}

GET /admin/leads (requires Authorization header)
GET /admin/quotes (requires Authorization header)
```

Response Format

All API responses should follow this format:

```json
{
  "success": true,
  "data": [],
  "meta": {
    "page": 1,
    "total": 100,
    "limit": 10
  },
  "error": null
}
```

Troubleshooting

Common Issues

1. Forms not submitting offline
   · Check if localStorage is enabled
   · Verify mock mode is properly configured
2. API calls failing
   · Check CORS configuration on backend
   · Verify API_BASE URL is correct
   · Check browser console for errors
3. Mobile navigation not working
   · Ensure JavaScript is enabled
   · Check for CSS conflicts
4. Images not loading
   · Verify file paths in HTML
   · Check image file permissions
   · Ensure correct image format

Debugging

1. Open browser developer tools (F12)
2. Check Console for errors
3. Check Network tab for API calls
4. Check Application tab for localStorage

Support

For issues or questions:

1. Check the browser console for errors
2. Verify all configuration variables are set
3. Ensure file paths are correct
4. Contact: greensrot.organics@gmail.com

License

This project is for internal use. All rights reserved.

---

GreenSrot Organics - Transforming agricultural waste into sustainable energy

```

## 15. Assets Placeholder Instructions

Create a simple `logo.png` (200x200px) and placeholder images in the `assets/` folder. You can use these temporary placeholders or create your own:

### Simple Logo (create as logo.png)
```

🎯 GreenSrot
Organics

```

### Hero Background (hero-bg.jpg)
A green field or farm background image

### Placeholder Image (placeholder.jpg)
A generic agricultural/ farming related image

## Summary

This complete frontend implementation includes:

1. **All 7 required HTML pages** with responsive design
2. **Centralized CSS** with CSS variables for easy customization
3. **Modular JavaScript** with API client, form handling, and inventory management
4. **Mock mode** for offline development
5. **Form validation** and submission queue for offline support
6. **Dashboard** with admin functionality
7. **SEO optimization** with meta tags and structured data
8. **Accessibility features** throughout
9. **Service Worker** for PWA capabilities (optional)
10. **Complete documentation** in README.md

The frontend is ready to use immediately by:
1. Replacing the configuration variables in `/js/api.js`
2. Adding your logo and images to the `assets/` folder
3. Opening `index.html` in a browser

The mock mode allows full functionality without a backend, and the API client automatically handles online/offline transitions with queued submissions.