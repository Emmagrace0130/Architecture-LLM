# AI Architectural Floor Plan Generator

## Website Functional Specification and User Flow

Build a web-based AI architectural floor-plan generator that allows a
user to describe the type of house they want, answer follow-up questions
from an AI, generate multiple floor-plan options, view the plans,
download them as PDFs, and save them to their account.

The application should feel like a combination of an AI chat interface
and an architectural design application.

The AI floor-plan generator will ultimately connect to the architectural
rule set, building-code/RAG system, and 3D/BIM modeling system
separately.

------------------------------------------------------------------------

# 1. Global Website Structure

The website should have a persistent navigation system.

Main navigation items:

-   Home
-   Generate
-   Login / Account
-   My Plans
-   Plans / Pricing

The navigation should remain simple and minimal.

If the user is logged in, replace "Login" with an Account/Profile
option.

Users should be able to move between:

**Home → Generate → Generated Plans → Plan Detail → My Plans**

without losing their generated project information.

------------------------------------------------------------------------

# 2. Home Screen

The Home screen is primarily a landing page introducing the AI
floor-plan generator.

## Hero Section

Display a large architectural/house-themed hero graphic.

Main headline:

**"Create Your Custom Home Plans in Seconds"**

Include a prominent **GET STARTED** button.

The Get Started button should take the user directly to the Generate
screen.

Below the hero section, additional informational sections can explain
how the AI floor-plan generation system works.

The visual design should be architectural, modern, minimal, and
professional.

------------------------------------------------------------------------

# 3. Generate Screen

The Generate screen is the primary AI interaction interface.

It should function similarly to an AI chatbot.

The user should see:

-   AI conversation area
-   User conversation area
-   Text input field
-   Send button
-   Optional project information/sidebar
-   Optional small floor-plan preview once generation begins

The AI should guide the user through defining the house rather than
requiring the user to complete a complicated form.

------------------------------------------------------------------------

# 4. Initial AI Question

When the Generate screen opens, the AI should begin the conversation
automatically.

Example:

**AI:**\
"What would you like to build?"

The user can answer naturally.

Example:

**User:**\
"3 bedroom, 2 bathroom, 2 story, approximately 1,500 square feet."

The system must extract structured architectural requirements from the
natural-language response.

Example internal project data:

``` text
project_type = residential
bedrooms = 3
bathrooms = 2
stories = 2
target_square_footage = 1500
```

Do not require the user to format this information manually.

------------------------------------------------------------------------

# 5. AI Follow-Up Questions

After receiving the initial requirements, the AI should determine what
additional information is needed before generating the floor plan.

The AI should ask relevant follow-up questions conversationally.

Do not ask every possible question if the information is unnecessary.

Examples of follow-up information include:

-   Garage required?
-   Number of garage spaces?
-   Dedicated dining room?
-   Kitchen island?
-   Island seating?
-   Open-concept kitchen/living area?
-   Primary bedroom location?
-   Primary bedroom on first floor?
-   Walk-in closets?
-   Pantry?
-   Laundry room or laundry closet?
-   Front porch?
-   Rear porch?
-   Deck?
-   Balcony?
-   Office?
-   Bonus room?
-   Butler's pantry?
-   Game room?
-   Theater?
-   Mechanical room?
-   Preferred overall architectural arrangement?
-   Any special rooms or requirements?

The AI should continue asking questions until it has enough information
to produce a reasonable floor plan.

The AI should not unnecessarily interrogate the user.

If information is not provided, the AI should use the architectural
design rules and default assumptions defined elsewhere in the system.

------------------------------------------------------------------------

# 6. Architectural Rule Engine

Before creating geometry, the AI must convert the conversation into
structured architectural requirements.

The generator should distinguish between:

1.  User Requirements
2.  Hard Architectural/Code Constraints
3.  Default Design Rules
4.  Design Preferences / Heuristics

User requirements should normally override design preferences but must
not override applicable hard safety/code constraints.

The architectural rule set provided separately should control items
including:

-   Minimum room dimensions
-   Bedroom requirements
-   Bathroom dimensions
-   Door sizes
-   Wall thicknesses
-   Hallway widths
-   Kitchen requirements
-   Kitchen clearances
-   Kitchen work triangle
-   Closets
-   Laundry configurations
-   Mechanical spaces
-   Stair geometry
-   Egress
-   Room adjacency
-   Dining requirements
-   Public/private zoning
-   Circulation
-   Exterior access
-   Deck/balcony relationships
-   Specialty spaces

------------------------------------------------------------------------

# 7. Room Relationship Graph

Before generating the actual geometric floor plan, create an internal
room relationship/adjacency graph.

Example:

``` text
Kitchen ↔ Living Room = HIGH PRIORITY
Kitchen ↔ Dining = HIGH PRIORITY
Kitchen ↔ Pantry = HIGH PRIORITY
Primary Bedroom ↔ Primary Bathroom = REQUIRED
Bedroom ↔ Closet = REQUIRED
Bedroom ↔ Bathroom = PREFERRED
Laundry ↔ Bedrooms = PREFERRED
Living Room ↔ Exterior Deck = PREFERRED
```

Use this relationship graph to determine the general organization of the
house before producing exact walls.

The system should think about architectural relationships first and
geometry second.

------------------------------------------------------------------------

# 8. Generating Floor Plan Options

Once sufficient information has been collected, the user should be able
to generate floor plans.

The system should generate approximately **3 floor plan options** by
default.

Each option should satisfy the same user requirements but use a
different spatial configuration.

Use different generation seeds to produce different arrangements.

For example:

-   **Option 1:** Central living area with bedroom wing.
-   **Option 2:** Linear/open-concept arrangement.
-   **Option 3:** Split-bedroom arrangement.

The alternatives should be meaningfully different rather than simply
moving individual walls slightly.

------------------------------------------------------------------------

# 9. Floor Plan Validation

Every generated option must be validated before being shown to the user.

Check:

-   Required rooms exist
-   Bedroom count is correct
-   Bathroom count is correct
-   Story count is correct
-   Approximate square footage is correct
-   Rooms satisfy minimum dimensions
-   Doors are usable
-   Doors do not create unreasonable collisions
-   Hallways satisfy minimum widths
-   Kitchen clearances work
-   Kitchen appliances fit
-   Bathroom fixtures fit
-   Closets fit
-   Stairs work when required
-   Bedrooms have required egress
-   Circulation is logical
-   Rooms are accessible
-   Required room adjacencies are satisfied
-   Furniture can reasonably fit
-   Exterior doors function correctly
-   Plan follows the architectural rule set

Invalid plans should automatically be rejected or corrected before being
presented.

------------------------------------------------------------------------

# 10. Generated Options Screen

After generation, display approximately three floor-plan options.

Each option should appear as a visual card containing:

-   Floor-plan thumbnail
-   Option number/name
-   Approximate square footage
-   Bedroom count
-   Bathroom count
-   Story count
-   Button to view the plan

Example:

``` text
OPTION 1
1,498 SF
3 BED
2 BATH
2 STORIES

[VIEW PLAN]
```

Allow the user to compare the generated options visually.

------------------------------------------------------------------------

# 11. Plan Detail Screen

When the user selects an option, open a larger Plan Detail screen.

Display:

-   Large floor-plan drawing
-   Plan name
-   Square footage
-   Bedrooms
-   Bathrooms
-   Stories
-   Major project specifications

The plan drawing should be properly scaled and should eventually be
generated from the connected architectural/BIM modeling system rather
than being only an AI-generated image.

Include actions such as:

-   Download PDF
-   Save to My Plans
-   Generate Similar Option
-   Create New Variation
-   Return to Options

------------------------------------------------------------------------

# 12. Download Floor Plan

The user should be able to download the generated floor plan as a PDF.

The PDF should preserve the architectural drawing at the correct scale
whenever possible.

The downloaded document should include basic project information such
as:

-   Plan name
-   Square footage
-   Bedrooms
-   Bathrooms
-   Stories
-   Floor-plan drawing

Future versions may include:

-   Dimensions
-   Room labels
-   Door/window tags
-   Schedules
-   Code information
-   Additional sheets

------------------------------------------------------------------------

# 13. My Plans

Logged-in users should have a **My Plans** section.

This should function as a project library.

Display saved plans as cards.

Each card should contain:

-   Floor-plan thumbnail
-   Plan/project name
-   Basic information
-   Date created or modified

Selecting a plan should reopen the project.

Users should eventually be able to:

-   Open plan
-   Rename plan
-   Duplicate plan
-   Generate variations
-   Download PDF
-   Delete plan

Project information and AI conversation history should be stored so the
user can return to a project later.

------------------------------------------------------------------------

# 14. Account System

Create a user account system.

Users should be able to:

-   Sign up
-   Log in
-   Log out
-   View account
-   Access saved plans
-   Manage their projects

Generated plans should be associated with the user's account.

Anonymous users may be allowed to experiment with generation, but
saving/downloading can optionally require an account.

------------------------------------------------------------------------

# 15. Plans / Pricing Page

Create a Plans or Pricing section.

Potential pricing structure:

## Free

-   Limited number of generated plans
-   Basic AI generation
-   Basic floor-plan viewing

## Paid

-   Approximately \$25/month
-   Unlimited or substantially increased plan generation
-   Saved project library
-   PDF downloads
-   Additional AI features
-   Advanced plan variations

## Free Student Version

Students may receive free or discounted access after verifying student
status using a `.edu` email address.

The exact pricing and generation limits should be configurable rather
than hard-coded.

------------------------------------------------------------------------

# 16. AI Project Memory

The AI must maintain project-specific memory during a design session.

For example, if the user previously specified:

-   3 bedrooms
-   2 bathrooms
-   1,500 SF
-   2 stories
-   No dining room
-   Kitchen island with seating
-   Rear deck

the AI should remember those requirements throughout the project.

The user should not have to repeatedly provide the same information.

The structured project requirements should be stored separately from the
raw conversation.

------------------------------------------------------------------------

# 17. User Changes

Users should be able to modify the design conversationally.

Examples:

**User:**\
"Make the primary bedroom larger."

**User:**\
"Move the laundry closer to the bedrooms."

**User:**\
"I don't like this kitchen arrangement."

**User:**\
"Give me another version with the bedrooms separated."

The AI should identify what changed and regenerate only what is
necessary while preserving the remaining project requirements.

The AI should understand the difference between a **new project** and a
**modification to an existing project**.

------------------------------------------------------------------------

# 18. Generation Seeds

The floor-plan generation engine should support generation seeds.

The same requirements can therefore generate multiple valid
architectural solutions.

Store:

-   Project requirements
-   Generation seed
-   Rule-set version
-   Generated geometry
-   Validation results

for each generated option.

This allows a design to be recreated later.

------------------------------------------------------------------------

# 19. Important Generation Principle

Do not use an image-generation model as the authoritative source for
architectural geometry.

The actual plan should be generated as structured geometry through the
architectural/modeling engine.

The AI should determine:

**Requirements → Relationships → Room Geometry → Walls → Doors/Windows →
Fixtures/Equipment → Validation → Drawing/Model Output**

An image or rendered preview can be created from that geometry.

The underlying geometry should remain measurable and editable.

------------------------------------------------------------------------

# 20. Basic User Flow

``` text
HOME
↓
GET STARTED
↓
GENERATE
↓
AI: "WHAT WOULD YOU LIKE TO BUILD?"
↓
USER DESCRIBES HOUSE
↓
AI EXTRACTS REQUIREMENTS
↓
AI ASKS NECESSARY FOLLOW-UP QUESTIONS
↓
REQUIREMENTS ARE FINALIZED
↓
ARCHITECTURAL RULE ENGINE APPLIED
↓
ROOM RELATIONSHIP GRAPH CREATED
↓
GENERATE MULTIPLE LAYOUT SEEDS
↓
CREATE FLOOR-PLAN GEOMETRY
↓
VALIDATE EACH PLAN
↓
REJECT/CORRECT INVALID OPTIONS
↓
DISPLAY APPROXIMATELY 3 VALID OPTIONS
↓
USER SELECTS PLAN
↓
PLAN DETAIL SCREEN
↓
SAVE / DOWNLOAD PDF / GENERATE VARIATION
↓
PLAN STORED IN "MY PLANS"
```

------------------------------------------------------------------------

# 21. Structured Project Program

The AI chat interface should not directly tell the modeling software
where to draw walls.

There should be an intermediate structured **Project Program** between
the conversational AI and the floor-plan generation engine.

Example:

``` text
PROJECT PROGRAM

Building Type: Single-Family Residential
Target Area: 1,500 SF
Stories: 2

REQUIRED SPACES:
- Living Room
- Kitchen
- Laundry
- Primary Bedroom
- Bedroom 2
- Bedroom 3
- Bathroom 1
- Bathroom 2

DINING:
- No dedicated dining room
- Kitchen island seating required

SPECIAL REQUIREMENTS:
- Rear deck
- Open kitchen/living relationship

DESIGN PRIORITIES:
- Kitchen adjacent to living room
- Efficient circulation
- Minimize hallway area
- Bedrooms grouped appropriately

GENERATION:
- Number of Options: 3
- Different seed for each option
```

The floor-plan engine should consume this structured program, apply the
architectural rule set, generate candidate layouts, score and validate
them, and send successful geometry into the connected 3D/BIM
environment.

------------------------------------------------------------------------

# 22. Recommended System Architecture

The core generation pipeline should follow this structure:

``` text
USER
  ↓
AI CONVERSATION
  ↓
NATURAL LANGUAGE REQUIREMENT EXTRACTION
  ↓
STRUCTURED PROJECT PROGRAM
  ↓
ARCHITECTURAL RULE / CONSTRAINT ENGINE
  ↓
ROOM RELATIONSHIP GRAPH
  ↓
LAYOUT GENERATOR
  ↓
MULTIPLE GENERATION SEEDS
  ↓
GEOMETRY GENERATION
  ↓
ARCHITECTURAL VALIDATION
  ↓
PLAN SCORING / RANKING
  ↓
BIM / 3D MODELING INTEGRATION
  ↓
FLOOR PLAN PREVIEW
  ↓
PDF / MODEL OUTPUT
  ↓
SAVE TO USER PROJECT
```

This separation is important because it prevents the LLM from being
responsible for exact architectural geometry.

The LLM should primarily handle:

-   Understanding user intent
-   Extracting requirements
-   Asking follow-up questions
-   Interpreting requested changes
-   Accessing architectural knowledge
-   Producing the structured project program

The deterministic/parametric floor-plan system should primarily handle:

-   Exact dimensions
-   Coordinates
-   Walls
-   Doors
-   Windows
-   Room boundaries
-   Fixtures
-   Equipment
-   Stairs
-   Clearances
-   Geometry
-   Scale
-   Constraint checking

The validation system should determine whether the generated solution
complies with the project's rules and requirements before it is shown to
the user.
