from chempy import Reaction, Substance
from dataclasses import dataclass
from drafter import *
from bakery import assert_equal

set_website_title("Chemistry Helper")
set_site_information(
    author="Arya Anilkumar",
    description="""A website that calculates limiting reactants,
    theoretical/percent yields, and interprets enthalpy values from a given reaction""",
    sources="Thanks to the TAs, Profs, and my friends",
    planning=["plan.pdf", "design.pdf", 'feedback.pdf', 'update.pdf'],
    links=["https://github.com/aryaanil-23/chemistry_help_final_project.git"]
)
hide_debug_information()
set_website_framed(False)


#dataclass definitions
@dataclass
class Compound:
    formula: str
    mass_g: float
    molar_mass: float
    coeff: int
    enthalpy: float
    
@dataclass
class HistoryEntry:
    reaction: str
    desired_product: str
    limiting_reactant: str
    theoretical_yield: float
    percent_yield: float
    enthalpy_rxn: float
        
@dataclass
class State:
    reaction_text: str
    reactants: dict[str, Compound]
    products: dict[str, Compound]
    desired_product: str
    limiting_reactant: str
    theoretical_yield: float
    enthalpy_rxn: float
    current_reactant: int
    current_product: int
    percent_yield: float
    history: list[HistoryEntry]
    
initial_state = State("",{}, {}, "", "", 0.0, 0.0, 0, 0, 0.0, [])

#route functions + helper functions definitions
@route
def index(state: State) -> Page:
    """
    Creates the home page where the user can input the
    reaction.
    
    Arg:
        state(State): the current state of the program
        
    Returns:
        Page: a page with the text box for the reaction and a button to
        route to the parse_reaction.
    """
    return Page(state, [
        Header('Reaction Entry Page', 3),
        "Welcome to your chemistry assistant that will help you do several reaction analyses.\n",
        "Enter a balanced reaction:\n",
        Text("Please enter coefficients a space off the molecule: \nexample: 2 H2 + O2 -> 2 H2O", style_color="crimson"),
        "\n",
        TextBox("reaction"),
        Button("Continue", "format_reaction"),
        Button("View History", "history_page")
               
        ])

@route
def history_page(state: State) -> Page:
    """
    Creates a page where the user can view previous data calculated from previous inputs. Utilized
    the .extend() method which unpacks an iterable and adds each element individually.
    
    Args:
        state(State): the current state of the program
    Returns:
        Page: a page with the history details and a button that routes back to index.
    """
    contents = [
        Header("History Page", 3)
        ]
    if not state.history:
        contents.append("No previous reactions.")
    else:
        for entry in state.history:
            contents.extend([
                f"Reaction: {entry.reaction}\n",
                f"Desired Product: {entry.desired_product}\n",
                f"Limiting Reactant: {entry.limiting_reactant}\n",
                f"Theoretical Yield: {round(entry.theoretical_yield, 3)} g\n",
                f"Percent Yield: {round(entry.percent_yield)} %\n"
                f"ΔHrxn: {round(entry.enthalpy_rxn, 2)} kJ/mol\n",
                "--------------------\n"
                ])
    contents.append(Button('Return', 'index'))
    return Page(state, contents) 

def build_reaction(reaction_text: str) -> Reaction:
    """
    Takes the reaction input a string of the reaction and converts it into a Reaction dataclass
    with attributes reac: dict[str, int] and prod: dict[str, int] where the str is the
    formula of the compound and the int is the molar coefficient it has in the reaction.
    
    Utilizes from_string method defined in chempy, that parses string text based
    off of arrow (->) between product and reactants, and then splits the induvidual
    compound into their corresponding dicts.
    
    Needs a reaction input of at least 1 reactant -> at least 1 product, with the molar
    coefficients separated from the compound.
    ex) 2 H2 + O2 -> 2 H2O
    
    Args:
        reaction_text: str of the reaction from the user input TextBox in index
    Returns:
        Reaction: dataclass imported from chempy that has the attributes
            reac: dict[str, int]
            prod: dict[str, int]
        where str is the formula of the compound and int is the molar coefficient
        from the reaction.
    """
    return Reaction.from_string(reaction_text)
assert_equal(build_reaction("2 H2 + O2 -> 2 H2O"),
             Reaction({"H2": 2, "O2": 1}, {"H2O": 2}))
assert_equal(build_reaction("NaOH + HCl -> NaCl + H2O"),
             Reaction({"NaOH": 1, "HCl": 1}, {"NaCl": 1, "H2O": 1}))
assert_equal(build_reaction("H2 -> 2 H"),
             Reaction({"H2": 1},{"H": 2}))

@route
def format_reaction(state: State, reaction: str) -> Page:
    """
    Formats the given Reaction dataclass into dictionaries of Reactants
    and Products that update the current state.
    
    Args:
        state: the current State of the reaction
        reaction: the user inputted reaction string from the TextBox on index page.
    Returns:
        Page: returns the reactant_page with the updated state.
    """
    if not reaction:
        return Page(state, [
            "Error: No Reaction found!\n",
            Button("Back", "index")
            ])
    state.reaction_text = reaction
    formatted_rxn = build_reaction(reaction)
    for reactant_formula, coeff in formatted_rxn.reac.items():
        state.reactants[reactant_formula] = Compound(
            reactant_formula, 0.0, Substance.from_formula(reactant_formula).mass,
            int(coeff), 0.0
            )
    for product_formula, coeff in formatted_rxn.prod.items():
        state.products[product_formula] = Compound(
            product_formula, 0.0, Substance.from_formula(product_formula).mass,
            int(coeff), 0.0
                )
    return reactant_page(state)

@route
def reactant_page(state: State) -> Page:
    """
    Creates a page that allows the user to input the mass and enthalpy value
    for a specific reactant.
    
    Args:
        state: current state of the program
    Returns:
        Page: page with the TextBox inputs for mass and enthalpy values and buttons
        to proceed or go back.
    """
    reactant_name = list(state.reactants.keys())[state.current_reactant]
    return Page(state, [
        Header("Reactants Information Page",3),
        "Please fill in the remaining information for your reactants. Feel free to look up any unknown values.\n",
        f"Reactant: {reactant_name} \n",
        
        "Mass(g):",
        TextBox("mass"),
        
        "\nEnthalpy(kJ/mol):",
        TextBox("enthalpy"),"\n",
        
        Button("Next", "save_reactant")
        
        ])


@route
def save_reactant(state: State, mass: str, enthalpy: str) -> Page:
    """
    Saves the reactant information that was submitted. Each reactant's information
    is saved induvidually from each reactant's specific page submission.
    
    Args:
        state: current state of the program
        mass: mass string value inputted in the TextBox from reactant_page
        enthalpy: enthalpy string value inputted in the TextBox from reactant_page
    Returns:
        If there are no more reactants to input information for the program moves on
        to the select_desired_product page.
        Otherwise, it goes back to the reactant_page to input the next reactant's
        information.
    """
    reactant_name = list(state.reactants.keys())[state.current_reactant]
    state.reactants[reactant_name].mass_g = float(mass)
    state.reactants[reactant_name].enthalpy = float(enthalpy)
    state.current_reactant += 1
    if state.current_reactant >= len(state.reactants.keys()):
        return select_desired_product(state)
    return reactant_page(state)


@route
def select_desired_product(state: State) -> Page:
    """
    A page where the user can select the desired product that they
    want to measure the yield of.
    
    Args:
        state: the current state of the reaction
    Returns:
        Page: a Page that allows the selection and then a button that links
        to the product_page
    """
    return Page(state, [
        Header('Target Product Page', 3),
        "Select the desired product:",
        SelectBox("desired_product", list(state.products.keys())),
        
        Button("Next", "product_page")
        ])

@route
def product_page(state: State, desired_product: str) -> Page:
    """
    Creates a page that allows the user to input the mass and enthalpy value
    for a specific reactant. It also saves the desired product formula to the
    state. 
    
    Args:
        state: current state of the program
    Returns:
        Page: page with the TextBox inputs for actual yield and enthalpy values and buttons
        to proceed or go back.
    """
    state.desired_product = desired_product
    product_name = list(state.products.keys())[state.current_product]
    return Page(state, [
        Header("Products Information Page", 3),
        "Please enter information for each product. Each product will be on a separate page.\n",
        f"Product: {product_name}\n",
        
        "Actual Yield(g) \n(input 0.0 if this product is not the Desired Product):\n",
        TextBox("actual_yield"),
        
        "\nEnthalpy(kJ/mol):",
        TextBox("enthalpy"), "\n",
        
        Button("Next", "save_product"),
        Button("Back", "select_desired_product")
        ])

@route
def save_product(state: State, actual_yield: str, enthalpy: str) -> Page:
    """
    Saves the product information that was submitted. Each product's information
    is saved induvidually from each product's specific page submission.
    
    Args:
        state: current state of the program
        actual_yield: actual yield string value inputted in the TextBox from product_page
        enthalpy: enthalpy string value inputted in the TextBox from product_page
    Returns:
        If there are no more products to input information for the program moves on
        to the theoretical_yield_page.
        Otherwise, it goes back to the product_page to input the next product's
        information.
    """
    product_name = list(state.products.keys())[state.current_product]
    state.products[product_name].mass_g = float(actual_yield)
    state.products[product_name].enthalpy = float(enthalpy)
    state.current_product += 1
    if state.current_product >= len(state.products.keys()):
        return theoretical_yield_page(state)
    return product_page(state, state.desired_product)
    
@route
def theoretical_yield_page(state: State) -> Page:
    """
    Shows the theoretical yield, limiting reactant, and percent yield information
    from the given state.
    
    Args:
        state: the current state of the program
    Returns:
        Page: a page stating the limiting reactant, theoretical yield, and percent
        yield and a buttons to proceed to enthalpy_page or back.
            If no reactants are found, it produces an error message and provides a
            button to return back to index page.
    """
    if not state.reactants:
        return Page(state, [
            "No reactants found to perform theoretical yield analysis on.",
            Button("Return", "index")
            ])
    
    list_of_reactants = list(state.reactants.values())
    limiting_reac = list_of_reactants[0]
    desired_prod = state.products[state.desired_product]
    
    for reactant in list_of_reactants:
        yield_LR = ((limiting_reac.mass_g / limiting_reac.molar_mass)
        * (desired_prod.coeff/limiting_reac.coeff)
        * desired_prod.molar_mass
                    )
        
        theoretical_yield = yield_LR
        
        yield_current_reac = ((reactant.mass_g / reactant.molar_mass)
        * (desired_prod.coeff/reactant.coeff)
        * desired_prod.molar_mass)
        
        if yield_current_reac < yield_LR:
            limiting_reac = reactant
            theoretical_yield = yield_current_reac
        state.limiting_reactant = limiting_reac.formula
        state.theoretical_yield = yield_current_reac
        
        state.percent_yield = round((state.products[state.desired_product].mass_g/state.theoretical_yield)*100, 2)
    return Page(state, [
            Header('Limiting Reactant and Yield Information Page',3),
            "The limiting reactant is:",
            state.limiting_reactant, '\n',
            "Theoretical yield:",
            round(state.theoretical_yield, 3), 'g\n',
            "Percent yield:",
            state.percent_yield,
            "%\n",
            Button("Next", "enthalpy_page")
            ])
@route
def enthalpy_page(state: State) -> Page:
    """
    Creates a page that shows the enthalpy value for the reaction and the type of
    reaction.
    
    Args:
        state: current state of the program
    Returns:
        Page: shows the enthalpy values and the type of reaction as well as a button
        to return to index.
    """
    total_H_reac = 0.0
    for reactant in state.reactants.values():
        total_H_reac += (reactant.coeff*reactant.enthalpy)
    total_H_prod = 0.0
    for product in state.products.values():
        total_H_prod += (product.coeff*product.enthalpy)
    state.enthalpy_rxn = total_H_prod - total_H_reac
    
    if state.enthalpy_rxn < 0:
        reaction_type = "Exothermic"
    else:
        reaction_type = "Endothermic"
    return Page(state, [
        Header("Heat of Reaction Page",3),
        "The heat of reaction is:",
        round(state.enthalpy_rxn,2), "kJ/mol",
        "\nThe reaction type is:", reaction_type,
        
        Button("Return", "save_and_reset")
        ])


@route
def save_and_reset(state: State) -> Page:
    """
    Saves entry to the history of the state and resets the state to initial so that users can input
    same reaction more than once.
    """
    state.history.append(
        HistoryEntry(
            state.reaction_text,
            state.desired_product,
            state.limiting_reactant,
            state.theoretical_yield,
            state.percent_yield,
            state.enthalpy_rxn
            )
        )
    return index(State("",{}, {}, "", "", 0.0, 0.0, 0, 0, 0.0, state.history))

#route functions tests from Drafter

assert_equal(index(State(reaction_text='', reactants={}, products={}, desired_product='', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=0, current_product=0, percent_yield=0.0, history=[HistoryEntry(reaction='2 H2 + O2 -> 2 H2O', desired_product='H2O', limiting_reactant='O2', theoretical_yield=3.3780236264766548, percent_yield=59.21, enthalpy_rxn=-247.84000000000003)])),
    Page(State(reaction_text='',
          reactants={},
          products={},
          desired_product='',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=0,
          current_product=0,
          percent_yield=0.0,
          history=[HistoryEntry(reaction='2 H2 + O2 -> 2 H2O',
                                desired_product='H2O',
                                limiting_reactant='O2',
                                theoretical_yield=3.3780236264766548,
                                percent_yield=59.21,
                                enthalpy_rxn=-247.84000000000003)]), [
        Header('Reaction Entry Page', 3),
        ('Welcome to your chemistry assistant that will help you do several reaction '
         'analyses.\n'),
        'Enter a balanced reaction:\n',
        Text('Please enter coefficients a space off the molecule: \nexample: 2 H2 + O2 -> 2 H2O', style_color='crimson'),
        '\n',
        TextBox('reaction'),
        Button('Continue', 'format_reaction'),
        Button('View History', 'history_page'),
    ]))

assert_equal(history_page(State(reaction_text='', reactants={}, products={}, desired_product='', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=0, current_product=0, percent_yield=0.0, history=[HistoryEntry(reaction='2 H2 + O2 -> 2 H2O', desired_product='H2O', limiting_reactant='O2', theoretical_yield=3.3780236264766548, percent_yield=59.21, enthalpy_rxn=-247.84000000000003)])),
    Page(State(reaction_text='',
          reactants={},
          products={},
          desired_product='',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=0,
          current_product=0,
          percent_yield=0.0,
          history=[HistoryEntry(reaction='2 H2 + O2 -> 2 H2O',
                                desired_product='H2O',
                                limiting_reactant='O2',
                                theoretical_yield=3.3780236264766548,
                                percent_yield=59.21,
                                enthalpy_rxn=-247.84000000000003)]), [
        Header('History Page', 3),
        'Reaction: 2 H2 + O2 -> 2 H2O\n',
        'Desired Product: H2O\n',
        'Limiting Reactant: O2\n',
        'Theoretical Yield: 3.378 g\n',
        'Percent Yield: 59 %\nΔHrxn: -247.84 kJ/mol\n',
        '--------------------\n',
        Button('Return', 'index'),
    ]))

assert_equal(save_and_reset(State(reaction_text='2 H2 + O2 -> 2 H2O', reactants={'H2': Compound(formula='H2', mass_g=3.0, molar_mass=2.016, coeff=2, enthalpy=-263.0), 'O2': Compound(formula='O2', mass_g=3.0, molar_mass=31.998, coeff=1, enthalpy=2.0)}, products={'H2O': Compound(formula='H2O', mass_g=2.0, molar_mass=18.015, coeff=2, enthalpy=-385.92)}, desired_product='H2O', limiting_reactant='O2', theoretical_yield=3.3780236264766548, enthalpy_rxn=-247.84000000000003, current_reactant=2, current_product=1, percent_yield=59.21, history=[])),
    Page(State(reaction_text='',
          reactants={},
          products={},
          desired_product='',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=0,
          current_product=0,
          percent_yield=0.0,
          history=[HistoryEntry(reaction='2 H2 + O2 -> 2 H2O',
                                desired_product='H2O',
                                limiting_reactant='O2',
                                theoretical_yield=3.3780236264766548,
                                percent_yield=59.21,
                                enthalpy_rxn=-247.84000000000003)]), [
        Header('Reaction Entry Page', 3),
        ('Welcome to your chemistry assistant that will help you do several reaction '
         'analyses.\n'),
        'Enter a balanced reaction:\n',
        Text('Please enter coefficients a space off the molecule: \nexample: 2 H2 + O2 -> 2 H2O', style_color='crimson'),
        '\n',
        TextBox('reaction'),
        Button('Continue', 'format_reaction'),
        Button('View History', 'history_page'),
    ]))

assert_equal(enthalpy_page(State(reaction_text='2 H2 + O2 -> 2 H2O', reactants={'H2': Compound(formula='H2', mass_g=3.0, molar_mass=2.016, coeff=2, enthalpy=-263.0), 'O2': Compound(formula='O2', mass_g=3.0, molar_mass=31.998, coeff=1, enthalpy=2.0)}, products={'H2O': Compound(formula='H2O', mass_g=2.0, molar_mass=18.015, coeff=2, enthalpy=-385.92)}, desired_product='H2O', limiting_reactant='O2', theoretical_yield=3.3780236264766548, enthalpy_rxn=0.0, current_reactant=2, current_product=1, percent_yield=59.21, history=[])),
    Page(State(reaction_text='2 H2 + O2 -> 2 H2O',
          reactants={'H2': Compound(formula='H2',
                                    mass_g=3.0,
                                    molar_mass=2.016,
                                    coeff=2,
                                    enthalpy=-263.0),
                     'O2': Compound(formula='O2',
                                    mass_g=3.0,
                                    molar_mass=31.998,
                                    coeff=1,
                                    enthalpy=2.0)},
          products={'H2O': Compound(formula='H2O',
                                    mass_g=2.0,
                                    molar_mass=18.015,
                                    coeff=2,
                                    enthalpy=-385.92)},
          desired_product='H2O',
          limiting_reactant='O2',
          theoretical_yield=3.3780236264766548,
          enthalpy_rxn=-247.84000000000003,
          current_reactant=2,
          current_product=1,
          percent_yield=59.21,
          history=[]), [
        Header('Heat of Reaction Page', 3),
        'The heat of reaction is:',
        -247.84,
        'kJ/mol',
        '\nThe reaction type is:',
        'Exothermic',
        Button('Return', 'save_and_reset'),
    ]))

assert_equal(save_product(State(reaction_text='2 H2 + O2 -> 2 H2O', reactants={'H2': Compound(formula='H2', mass_g=3.0, molar_mass=2.016, coeff=2, enthalpy=-263.0), 'O2': Compound(formula='O2', mass_g=3.0, molar_mass=31.998, coeff=1, enthalpy=2.0)}, products={'H2O': Compound(formula='H2O', mass_g=0.0, molar_mass=18.015, coeff=2, enthalpy=0.0)}, desired_product='H2O', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=2, current_product=0, percent_yield=0.0, history=[]), '2', '-385.92'),
    Page(State(reaction_text='2 H2 + O2 -> 2 H2O',
          reactants={'H2': Compound(formula='H2',
                                    mass_g=3.0,
                                    molar_mass=2.016,
                                    coeff=2,
                                    enthalpy=-263.0),
                     'O2': Compound(formula='O2',
                                    mass_g=3.0,
                                    molar_mass=31.998,
                                    coeff=1,
                                    enthalpy=2.0)},
          products={'H2O': Compound(formula='H2O',
                                    mass_g=2.0,
                                    molar_mass=18.015,
                                    coeff=2,
                                    enthalpy=-385.92)},
          desired_product='H2O',
          limiting_reactant='O2',
          theoretical_yield=3.3780236264766548,
          enthalpy_rxn=0.0,
          current_reactant=2,
          current_product=1,
          percent_yield=59.21,
          history=[]), [
        Header('Limiting Reactant and Yield Information Page', 3),
        'The limiting reactant is:',
        'O2',
        '\n',
        'Theoretical yield:',
        3.378,
        'g\n',
        'Percent yield:',
        59.21,
        '%\n',
        Button('Next', 'enthalpy_page'),
    ]))

assert_equal(product_page(State(reaction_text='2 H2 + O2 -> 2 H2O', reactants={'H2': Compound(formula='H2', mass_g=3.0, molar_mass=2.016, coeff=2, enthalpy=-263.0), 'O2': Compound(formula='O2', mass_g=3.0, molar_mass=31.998, coeff=1, enthalpy=2.0)}, products={'H2O': Compound(formula='H2O', mass_g=0.0, molar_mass=18.015, coeff=2, enthalpy=0.0)}, desired_product='', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=2, current_product=0, percent_yield=0.0, history=[]), 'H2O'),
    Page(State(reaction_text='2 H2 + O2 -> 2 H2O',
          reactants={'H2': Compound(formula='H2',
                                    mass_g=3.0,
                                    molar_mass=2.016,
                                    coeff=2,
                                    enthalpy=-263.0),
                     'O2': Compound(formula='O2',
                                    mass_g=3.0,
                                    molar_mass=31.998,
                                    coeff=1,
                                    enthalpy=2.0)},
          products={'H2O': Compound(formula='H2O',
                                    mass_g=0.0,
                                    molar_mass=18.015,
                                    coeff=2,
                                    enthalpy=0.0)},
          desired_product='H2O',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=2,
          current_product=0,
          percent_yield=0.0,
          history=[]), [
        Header('Products Information Page', 3),
        ('Please enter information for each product. Each product will be on a '
         'separate page.\n'),
        'Product: H2O\n',
        'Actual Yield(g) \n(input 0.0 if this product is not the Desired Product):\n',
        TextBox('actual_yield'),
        '\nEnthalpy(kJ/mol):',
        TextBox('enthalpy'),
        '\n',
        Button('Next', 'save_product'),
        Button('Back', 'select_desired_product'),
    ]))

assert_equal(save_reactant(State(reaction_text='2 H2 + O2 -> 2 H2O', reactants={'H2': Compound(formula='H2', mass_g=3.0, molar_mass=2.016, coeff=2, enthalpy=-263.0), 'O2': Compound(formula='O2', mass_g=0.0, molar_mass=31.998, coeff=1, enthalpy=0.0)}, products={'H2O': Compound(formula='H2O', mass_g=0.0, molar_mass=18.015, coeff=2, enthalpy=0.0)}, desired_product='', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=1, current_product=0, percent_yield=0.0, history=[]), '3', '2'),
    Page(State(reaction_text='2 H2 + O2 -> 2 H2O',
          reactants={'H2': Compound(formula='H2',
                                    mass_g=3.0,
                                    molar_mass=2.016,
                                    coeff=2,
                                    enthalpy=-263.0),
                     'O2': Compound(formula='O2',
                                    mass_g=3.0,
                                    molar_mass=31.998,
                                    coeff=1,
                                    enthalpy=2.0)},
          products={'H2O': Compound(formula='H2O',
                                    mass_g=0.0,
                                    molar_mass=18.015,
                                    coeff=2,
                                    enthalpy=0.0)},
          desired_product='',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=2,
          current_product=0,
          percent_yield=0.0,
          history=[]), [
        Header('Target Product Page', 3),
        'Select the desired product:',
        SelectBox('desired_product', ['H2O'], ''),
        Button('Next', 'product_page'),
    ]))

assert_equal(save_reactant(State(reaction_text='2 H2 + O2 -> 2 H2O', reactants={'H2': Compound(formula='H2', mass_g=0.0, molar_mass=2.016, coeff=2, enthalpy=0.0), 'O2': Compound(formula='O2', mass_g=0.0, molar_mass=31.998, coeff=1, enthalpy=0.0)}, products={'H2O': Compound(formula='H2O', mass_g=0.0, molar_mass=18.015, coeff=2, enthalpy=0.0)}, desired_product='', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=0, current_product=0, percent_yield=0.0, history=[]), '3', '-263'),
    Page(State(reaction_text='2 H2 + O2 -> 2 H2O',
          reactants={'H2': Compound(formula='H2',
                                    mass_g=3.0,
                                    molar_mass=2.016,
                                    coeff=2,
                                    enthalpy=-263.0),
                     'O2': Compound(formula='O2',
                                    mass_g=0.0,
                                    molar_mass=31.998,
                                    coeff=1,
                                    enthalpy=0.0)},
          products={'H2O': Compound(formula='H2O',
                                    mass_g=0.0,
                                    molar_mass=18.015,
                                    coeff=2,
                                    enthalpy=0.0)},
          desired_product='',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=1,
          current_product=0,
          percent_yield=0.0,
          history=[]), [
        Header('Reactants Information Page', 3),
        ('Please fill in the remaining information for your reactants. Feel free to '
         'look up any unknown values.\n'),
        'Reactant: O2 \n',
        'Mass(g):',
        TextBox('mass'),
        '\nEnthalpy(kJ/mol):',
        TextBox('enthalpy'),
        '\n',
        Button('Next', 'save_reactant')
    ]))

assert_equal(format_reaction(State(reaction_text='', reactants={}, products={}, desired_product='', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=0, current_product=0, percent_yield=0.0, history=[]), '2 H2 + O2 -> 2 H2O'),
    Page(State(reaction_text='2 H2 + O2 -> 2 H2O',
          reactants={'H2': Compound(formula='H2',
                                    mass_g=0.0,
                                    molar_mass=2.016,
                                    coeff=2,
                                    enthalpy=0.0),
                     'O2': Compound(formula='O2',
                                    mass_g=0.0,
                                    molar_mass=31.998,
                                    coeff=1,
                                    enthalpy=0.0)},
          products={'H2O': Compound(formula='H2O',
                                    mass_g=0.0,
                                    molar_mass=18.015,
                                    coeff=2,
                                    enthalpy=0.0)},
          desired_product='',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=0,
          current_product=0,
          percent_yield=0.0,
          history=[]), [
        Header('Reactants Information Page', 3),
        ('Please fill in the remaining information for your reactants. Feel free to '
         'look up any unknown values.\n'),
        'Reactant: H2 \n',
        'Mass(g):',
        TextBox('mass'),
        '\nEnthalpy(kJ/mol):',
        TextBox('enthalpy'),
        '\n',
        Button('Next', 'save_reactant')
    ]))

assert_equal(index(State(reaction_text='', reactants={}, products={}, desired_product='', limiting_reactant='', theoretical_yield=0.0, enthalpy_rxn=0.0, current_reactant=0, current_product=0, percent_yield=0.0, history=[])),
    Page(State(reaction_text='',
          reactants={},
          products={},
          desired_product='',
          limiting_reactant='',
          theoretical_yield=0.0,
          enthalpy_rxn=0.0,
          current_reactant=0,
          current_product=0,
          percent_yield=0.0,
          history=[]), [
        Header('Reaction Entry Page', 3),
        ('Welcome to your chemistry assistant that will help you do several reaction '
         'analyses.\n'),
        'Enter a balanced reaction:\n',
        Text('Please enter coefficients a space off the molecule: \nexample: 2 H2 + O2 -> 2 H2O', style_color='crimson'),
        '\n',
        TextBox('reaction'),
        Button('Continue', 'format_reaction'),
        Button('View History', 'history_page'),
    ]))

start_server(initial_state)
