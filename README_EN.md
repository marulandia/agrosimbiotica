# Agrosimbiótica - Agrobiodiversity Sustainability Biometric Diagnostic System (ASB)

> **Language / Idioma**: [English](#) | [Español](README.md)

A comprehensive Django platform designed for agricultural enterprises in Chile that facilitates sustainable management, productive process characterization, waste diagnostics, and participation in the circular economy.

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture and Modules](#architecture-and-modules)
- [Technologies Used](#technologies-used)
- [Installation and Setup](#installation-and-setup)
- [Project Structure](#project-structure)
- [Application Usage](#application-usage)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

**Agrosimbiótica** is a comprehensive web system that enables Chilean agricultural sector companies to:

- Register company profiles and multiple establishments
- Conduct production and waste management diagnostics
- Characterize economic activities and productive processes
- Manage the lifecycle of generated waste
- Participate in a residue trading marketplace (circular economy)
- Visualize agricultural infrastructure, governance, and investment projects geographically
- Generate performance benchmarks and personalized recommendations based on sustainability dimensions

The application supports the Chilean agricultural sector in implementing circular economy practices and sustainable resource management.

---

## Key Features

### User and Company Management
- User registration (natural persons and legal entities)
- Multi-company support per user
- Company profile management with sector, economic activities, and contacts
- Multiple establishment administration per company (headquarters, plants, warehouses, etc.)

### Productive Characterization
- Definition of economic activities per establishment
- Registration of species/products with annual quantities
- Creation of 12-month labor calendars (temporality matrix)
- Automatic waste derivation from productive activities
- Commercialization scope management (local, national, international)

### Production and Waste Diagnostics
- Multi-stage diagnostic workflow
- Registration of operational spaces (fields, plants, warehouses, laboratories, etc.)
- Waste generation characterization per space
- Registration of waste management practices
- Hazardous waste tracking

### Sustainability Assessment System
- Multi-dimensional questionnaire framework
- Scoring system by dimension and general maturity level
- Benchmark analysis comparing company performance
- Personalized recommendations based on scores
- Assessment history per establishment

### Circular Economy Marketplace
- Public listing of waste offers and demands
- Publication of available waste (type, quantity, state, restrictions)
- Publication of needed waste (type, minimum quantity, requirements)
- Supply-demand matching for waste valorization

### Geospatial Intelligence (Geovisor)
- Mapping of productive offerings by company
- Mapping of waste management infrastructure with capacity data
- Mapping of trade organizations and their territorial reach
- Mapping of governance elements (institutions, programs, instruments)
- Mapping of investment projects in circular economy and infrastructure
- GeoJSON support for territorial boundaries

---

## Architecture and Modules

### Django Modules

#### **accounts** - User and Establishment Management
Handles authentication, company profiles, and multiple establishments with productive characterization and waste diagnostics.

**Main models:**
- `EmpresaProfile`: Company profile with sector, roles, and economic activities
- `Establecimiento`: Multiple locations per company
- `CaracterizacionProductiva`: Productive activities per establishment
- `EspecieProducida`: Species/products with quantities
- `TemporalidadProductiva`: 12-month labor matrix
- `ResiduoDerivado`: Auto-generated waste from activities
- `DiagnosticoProductivo`: Production and waste diagnostic
- `EspacioOperativo`: Spaces where activities occur
- `ResiduoGenerado`: Waste quantification
- `GestionResiduo`: Waste management practices

#### **diagnostico** - Sustainability Assessment Engine
Questionnaire system to evaluate company sustainability with multi-dimensional scoring.

**Main models:**
- `Dimension`: Assessment categories
- `Pregunta`: Questions with flexible response types
- `Cuestionario`: Diagnostic sessions
- `Respuesta`: User responses
- `ResultadoDimension`: Scores by dimension
- `ResultadoGeneral`: General maturity level

#### **marketplace** - Residue Trading Platform
Connects waste generators with potential users for circular economy.

**Main models:**
- `OfertaResiduo`: Available waste to offer
- `DemandaResiduo`: Needed waste

#### **geovisor** - Geospatial Intelligence Layer
Manages geographic and institutional infrastructure data.

**Main models:**
- `OfertaEmpresa`: Productive offerings by company with economic classification
- `InfraestructuraResiduo`: Waste management facilities
- `Gremio`: Trade associations, cooperatives, and sector organizations
- `ElementoGobernanza`: Institutions, programs, and regulatory instruments
- `ProyectoInversion`: Investment projects in circular economy and infrastructure

#### **home** - Landing Page
Entry point for unauthenticated users.

---

## Technologies Used

### Backend
- **Django 5.2.6** - Python web framework
- **Python 3.9.18** - Runtime environment
- **PostgreSQL** - Database (production)
- **psycopg2-binary 2.9.9** - PostgreSQL adapter

### Web Server and Deployment
- **Gunicorn 21.2.0** - WSGI HTTP Server
- **Vercel** - Cloud deployment platform
- **WhiteNoise 6.6.0** - Static file serving

### Additional Libraries
- **dj-database-url 2.1.0** - Database configuration from URL

### Frontend
- Django Template Engine
- Bootstrap/Custom CSS
- JavaScript for dynamic form handling
- Toast notifications

### Geospatial
- JSONField for coordinates ({lat, lng} format)
- GeoJSON support for polygon/area mapping

---

## Installation and Setup

### Prerequisites

- Python 3.9.18
- PostgreSQL 12+
- pip (Python package manager)
- virtualenv (recommended)

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd agrosimbiotica
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create `.env` file in project root:
   ```
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DATABASE_URL=postgres://user:password@localhost:5432/agrosimbiotica
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Load initial data (optional)**
   ```bash
   python manage.py loaddata initial_data.json  # If exists
   ```

8. **Run development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Application: http://localhost:8000/
   - Admin panel: http://localhost:8000/admin/

---

## Project Structure

```
agrosimbiotica/
├── accounts/                 # User, company, and establishment management
│   ├── migrations/
│   ├── templates/           # Account templates
│   ├── models.py           # Company, establishment, characterization models
│   ├── views.py            # CRUD views
│   ├── forms.py            # Django forms
│   └── urls.py             # Accounts routes
├── diagnostico/             # Sustainability assessment system
│   ├── migrations/
│   ├── templates/
│   ├── models.py           # Dimension, question, questionnaire models
│   ├── views.py
│   └── urls.py
├── marketplace/             # Residue trading platform
│   ├── migrations/
│   ├── templates/
│   ├── models.py           # Offer/demand models
│   ├── views.py
│   └── urls.py
├── geovisor/               # Geospatial intelligence
│   ├── migrations/
│   ├── models.py           # Geographic models
│   └── admin.py
├── home/                    # Landing page
│   ├── templates/
│   ├── views.py
│   └── urls.py
├── agrosimbiotica/         # Project configuration
│   ├── settings.py         # Django settings
│   ├── urls.py             # Main routes
│   └── wsgi.py
├── staticfiles/            # Static files (production)
├── templates/              # Shared base templates
├── manage.py               # Django command-line utility
├── requirements.txt        # Python dependencies
├── runtime.txt             # Python version for Vercel
├── vercel.json             # Vercel configuration
├── build_files.sh          # Build script for Vercel
└── README.md               # Spanish README
└── README_EN.md            # This file
```

---

## Application Usage

### Main Workflow

1. **Registration and Authentication**
   - Register user account (natural person or legal entity)
   - Login

2. **Create Company Profile**
   - Enter company data (business name, sector, roles)
   - Define economic activities (ISIC codes)
   - Establish business contact

3. **Register Establishments**
   - Create establishments (headquarters, plants, warehouses, etc.)
   - Define geographic location (region, province, municipality)
   - Specify operational type

4. **Productive Characterization**
   - Select economic activities per establishment
   - Register produced species/products
   - Create temporality matrix (12 months)
   - Review automatically derived waste

5. **Production and Waste Diagnostics**
   - Initiate productive diagnostic
   - Register operational spaces
   - Characterize generated waste
   - Document waste management practices

6. **Sustainability Assessment**
   - Complete diagnostic questionnaire
   - Review scores by dimension
   - Analyze benchmark with other companies
   - Read personalized recommendations

7. **Circular Economy Marketplace**
   - Publish available waste offers
   - Publish needed waste demands
   - Explore marketplace for matching

8. **Geospatial Visualization**
   - Explore waste infrastructure map
   - Visualize investment projects
   - Identify nearby trade organizations
   - Review regional governance elements

---

## URL Structure

```
/                                    - Home page
/admin/                              - Django administration panel
/accounts/                           - User and company management
  /usuario/                          - User profile operations
  /empresa/                          - Company CRUD
  /establecimiento/                  - Establishment CRUD
  /caracterizacion/                  - Productive characterization
/diagnostico/                        - Sustainability assessments
  /historico/                        - Assessment history
  /dimensiones/                      - Dimension management
/marketplace/                        - Residue trading
  /ofertas/                          - Waste offers
  /demandas/                         - Waste demands
```

---

## Deployment

### Vercel Deployment

The project is configured for Vercel deployment:

1. **Configure environment variables in Vercel**
   - `SECRET_KEY`
   - `DEBUG=False`
   - `ALLOWED_HOSTS=.vercel.app,your-domain.com`
   - `DATABASE_URL` (Cloud PostgreSQL)

2. **Connect repository to Vercel**
   - Import project from GitHub/GitLab
   - Vercel will automatically detect configuration from `vercel.json`

3. **Build and Deploy**
   - Vercel will execute `build_files.sh` automatically
   - Static files will be served via WhiteNoise

### Manual Deployment

1. **Configure production server**
   ```bash
   # Install dependencies
   pip install -r requirements.txt

   # Configure environment variables
   export SECRET_KEY="..."
   export DEBUG=False
   export DATABASE_URL="..."

   # Run migrations
   python manage.py migrate

   # Collect static files
   python manage.py collectstatic --noinput
   ```

2. **Run with Gunicorn**
   ```bash
   gunicorn agrosimbiotica.wsgi:application --bind 0.0.0.0:8000
   ```

3. **Configure Nginx as reverse proxy** (recommended)

---

## Special Configurations

### Internationalization
- **Language**: Spanish (es-cl) - Chilean Spanish
- **Timezone**: America/Santiago - Chilean timezone
- All user-facing text is in Spanish

### Authentication
- `LOGIN_URL`: 'login' (accounts:login_usuario)
- `LOGIN_REDIRECT_URL`: Redirects to 'usuarios:perfil_empresa' if company exists
- `LOGOUT_REDIRECT_URL`: 'home:index'

### Database
- **Default primary key**: BigAutoField (supports large datasets)
- **JSONField usage**: For storing activity codes, geographic coordinates
- **Audit fields**: `fecha_creacion` and `fecha_actualizacion` in most models

### Security
- Django security middleware enabled
- CSRF protection active
- X-Frame options for clickjacking prevention
- Session-based authentication

---

## Classifications and Enumerations

### Productive Sectors
Agricultural, Manufacturing, Mining, Energy, Construction, Commerce, Tourism, Gastronomy, Transportation, Services

### Business Roles
Primary extraction, Producer, Packing, Industrial, Collection, Logistics, Distributor, Marketer, End user, Waste manager, among others

### Macrosectors
11 categories according to Chilean economic classification (ISIC)

### Waste Types (25+)
From organic to hazardous (batteries, oils, chemicals) and electronics

### Management Types
Reuse, recycling, composting, energy valorization, landfill, temporary storage, etc.

---

## Contributing

1. Fork the project
2. Create feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -m 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Open Pull Request

---

## License

[Specify license here]

---

## Contact

For questions or support, contact [your-email@example.com]

---

## Acknowledgments

This system has been developed to support the Chilean agricultural sector in transitioning towards sustainable practices and circular economy.
