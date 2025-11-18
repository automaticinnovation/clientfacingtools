# Branding Customization Guide

Learn how to customize the automation tools with your client's brand identity.

## Quick Start

1. Update `.env` file with brand information
2. Add company logo to `static/` directory
3. Choose brand colors
4. Restart services to apply changes

## Brand Elements

### Company Name

Update in `.env`:
```bash
COMPANY_NAME="Your Company Name"
```

Appears in:
- Page headers
- Email footers
- PDF reports
- Dashboard titles

### Company Logo

**File Requirements:**
- Location: `static/logo.png`
- Format: PNG (transparent background recommended)
- Size: 200x60 pixels optimal
- Max file size: 500KB

**Adding your logo:**
```bash
cp /path/to/your/logo.png static/logo.png
```

**Using custom path:**
```bash
COMPANY_LOGO_URL=/static/custom-logo.png
```

### Brand Colors

#### Primary Color
Main brand color - used for headers, buttons, primary elements

```bash
PRIMARY_COLOR=#1f77b4
```

#### Secondary Color
Accent color - used for highlights, secondary elements

```bash
SECONDARY_COLOR=#ff7f0e
```

**Color Format:** Hex codes (#RRGGBB)

**Popular Brand Color Examples:**
- Tech Blue: `#0066CC`
- Professional Gray: `#4A5568`
- Vibrant Green: `#10B981`
- Corporate Red: `#DC2626`
- Modern Purple: `#8B5CF6`

**Color Tools:**
- [Coolors](https://coolors.co/) - Color palette generator
- [Adobe Color](https://color.adobe.com/) - Color wheel
- [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) - Accessibility

### Theme

Choose light or dark theme:
```bash
THEME=light  # or 'dark'
```

## Advanced Customization

### Custom CSS

For advanced styling, edit `shared/ui_components.py`:

```python
def apply_branding():
    st.markdown(f"""
        <style>
        /* Header styling */
        .main-header {{
            background: linear-gradient(90deg, {Config.PRIMARY_COLOR}, {Config.SECONDARY_COLOR});
            border-radius: 15px;
        }}

        /* Custom font */
        @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap');
        html, body, [class*="css"] {{
            font-family: 'Roboto', sans-serif;
        }}

        /* Custom button style */
        .stButton>button {{
            background: linear-gradient(90deg, {Config.PRIMARY_COLOR}, {Config.SECONDARY_COLOR});
            border-radius: 25px;
        }}
        </style>
    """, unsafe_allow_html=True)
```

### Email Templates

Customize email templates in `templates/email/`:

**Example: Custom notification template**

```html
<!DOCTYPE html>
<html>
<head>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            background: white;
            padding: 20px;
        }
        .header {
            background: {{primary_color}};
            color: white;
            padding: 30px;
            text-align: center;
        }
        .logo {
            max-width: 200px;
            margin-bottom: 20px;
        }
        .content {
            padding: 30px;
            line-height: 1.6;
        }
        .button {
            display: inline-block;
            background: {{primary_color}};
            color: white;
            padding: 12px 30px;
            text-decoration: none;
            border-radius: 5px;
            margin: 20px 0;
        }
        .footer {
            text-align: center;
            color: #666;
            font-size: 12px;
            padding: 20px;
            border-top: 1px solid #eee;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" class="logo">
            <h1>{{title}}</h1>
        </div>
        <div class="content">
            {{content}}
        </div>
        <div class="footer">
            <p>&copy; {{year}} {{company_name}}. All rights reserved.</p>
        </div>
    </div>
</body>
</html>
```

### PDF Report Headers/Footers

Customize PDF reports in `tools/report_generator/report_engine.py`:

```python
def _add_header(self, canvas, doc):
    """Add custom header to PDF."""
    canvas.saveState()

    # Add logo
    if self.logo_path.exists():
        canvas.drawImage(
            str(self.logo_path),
            50, 750,
            width=100, height=30,
            preserveAspectRatio=True
        )

    # Add company name
    canvas.setFont('Helvetica-Bold', 16)
    canvas.setFillColor(Config.PRIMARY_COLOR)
    canvas.drawString(160, 760, Config.COMPANY_NAME)

    canvas.restoreState()

def _add_footer(self, canvas, doc):
    """Add custom footer to PDF."""
    canvas.saveState()

    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(colors.grey)

    # Page number
    page_num = f"Page {doc.page}"
    canvas.drawString(500, 30, page_num)

    # Footer text
    canvas.drawString(50, 30, Config.COMPANY_NAME)

    canvas.restoreState()
```

## Brand Consistency Checklist

- [ ] Company name updated in `.env`
- [ ] Logo added to `static/` directory
- [ ] Logo displays correctly in all tools
- [ ] Primary color reflects brand
- [ ] Secondary color complements primary
- [ ] Colors are accessible (good contrast)
- [ ] Email templates use brand colors
- [ ] PDF reports show company branding
- [ ] All text uses correct company name
- [ ] Theme (light/dark) matches preference

## Multi-Brand Support

For managing multiple client brands:

### Approach 1: Environment Variables

Create separate `.env` files:

```bash
# Client A
cp .env .env.client_a
# Update with Client A branding

# Client B
cp .env .env.client_b
# Update with Client B branding
```

Load appropriate environment:
```bash
ln -sf .env.client_a .env
docker-compose restart
```

### Approach 2: Brand Profiles

Create brand configuration files:

```json
// brands/client_a.json
{
    "company_name": "Acme Corporation",
    "logo_path": "static/acme_logo.png",
    "primary_color": "#0066CC",
    "secondary_color": "#FF6B00",
    "theme": "light"
}
```

Load in application:
```python
import json
from pathlib import Path

def load_brand_config(brand_name):
    config_path = Path(f"brands/{brand_name}.json")
    with open(config_path) as f:
        return json.load(f)
```

## White-Label Configuration

For completely white-labeled solutions:

```bash
# Remove all default branding references
COMPANY_NAME="Client Company"
APP_NAME="Automation Platform"

# Use client's logo
COMPANY_LOGO_URL=/static/client-logo.png

# Use client's domain
ALLOWED_ORIGINS=https://automation.clientdomain.com

# Use client's email domain
SMTP_FROM=automation@clientdomain.com
SMTP_FROM_NAME="Client Automation"
```

## Testing Branding

### Visual Testing Checklist

1. **Home Page**
   - [ ] Logo displays correctly
   - [ ] Company name is correct
   - [ ] Colors match brand

2. **Navigation**
   - [ ] Sidebar shows branding
   - [ ] Menu items use brand colors

3. **Forms**
   - [ ] Buttons use primary color
   - [ ] Form headers use branding

4. **Generated Content**
   - [ ] PDF reports show logo and colors
   - [ ] Email templates use branding
   - [ ] Exported files include branding

5. **Mobile View**
   - [ ] Logo scales appropriately
   - [ ] Colors work on mobile
   - [ ] Text is readable

### Automated Testing

```python
def test_branding():
    """Test that branding is applied correctly."""
    from shared.config import Config

    # Check company name is set
    assert Config.COMPANY_NAME != "Your Company"

    # Check logo exists
    logo_path = Path(Config.COMPANY_LOGO_URL.lstrip('/'))
    assert logo_path.exists(), "Logo file not found"

    # Check colors are valid hex codes
    import re
    hex_pattern = r'^#[0-9A-Fa-f]{6}$'
    assert re.match(hex_pattern, Config.PRIMARY_COLOR)
    assert re.match(hex_pattern, Config.SECONDARY_COLOR)

    print("✓ All branding checks passed")
```

## Common Branding Mistakes

❌ **Using default "Your Company" name**
✅ Update `COMPANY_NAME` in `.env`

❌ **Low resolution logo**
✅ Use high-quality PNG at recommended size

❌ **Poor color contrast**
✅ Test accessibility with contrast checker

❌ **Inconsistent branding across tools**
✅ Use shared configuration in `.env`

❌ **Forgetting to restart after changes**
✅ Restart services: `docker-compose restart`

## Brand Assets Organization

Recommended directory structure:

```
static/
├── logos/
│   ├── logo.png              # Main logo
│   ├── logo-dark.png         # Dark theme variant
│   ├── logo-icon.png         # Icon only
│   └── logo-full.png         # Full horizontal logo
├── images/
│   ├── background.jpg        # Optional backgrounds
│   └── placeholder.png       # Placeholder images
└── fonts/
    └── custom-font.woff2     # Custom fonts (if needed)
```

## Support

Need help with branding customization?

1. Review examples in `docs/examples/branding/`
2. Test changes in development environment first
3. Contact your automation consultant for assistance

---

**Remember:** Always test branding changes in a development environment before applying to production!
