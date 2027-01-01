"""'Fix it or call?' tips. Only simple, low-risk checks are suggested."""

TIPS = {
    'Plumbing': ('For a dripping tap or small leak, close the nearby water valve and keep a bucket under it.',
                 'Call if a pipe has burst, water is near electrical points, or the leak is inside a wall.'),
    'Electrical': ('Check whether the power is off for neighbours too. If only one bulb is out, switch it off, let it cool and change it.',
                   'Call for sparks, burning smells, shocks, hot switches or an MCB that keeps tripping. Do not open switchboards or wiring.'),
    'Cleaning': ('Wipe spills early and let fresh air in while cleaning. Never mix cleaning chemicals.',
                 'Call for deep cleaning, high windows or heavy stains.'),
    'Painting': ('Wipe a small mark with a soft damp cloth and test on a hidden spot first.',
                 'Call for damp patches, peeling walls or work needing a tall ladder.'),
    'AC Repair': ('Check the remote mode and temperature. With the AC switched off, clean the washable filter as the manual shows.',
                  'Call for poor cooling after that, ice, water leaks, burning smells or gas refilling.'),
    'Carpentry': ('Tighten a visibly loose handle or hinge screw.',
                  'Call for broken joints, sagging doors, termite damage or heavy furniture.'),
    'Washing Machine Repair': ('Check the tap is open, the door is shut, the load is balanced and the drain hose is not bent.',
                               'Switch it off and call for leaks, burning smells, loud noise or repeated error codes.'),
    'Refrigerator Repair': ('Check the plug, temperature setting and that the door seal closes fully.',
                            'Call if it still does not cool, trips the power or smells of burning. Do not open the compressor area.'),
    'Pest Control': ('Keep food covered, remove waste daily and dry damp corners.',
                     'Call for termites, rats or a repeated infestation. Keep children and pets away from treatments.'),
    'Gardening': ('Water early or late in the day and remove dead leaves by hand.',
                  'Call for tree cutting or branches near electric lines.'),
    'Appliance Installation': ('Read the manual and check the space and socket before the visit.',
                               'Call for geysers, gas appliances, chimneys or anything needing new wiring or drilling.'),
    'Home Sanitization': ('Open windows and clean surfaces with soap and water before disinfecting.',
                          'Call for whole-home treatment. Keep people and pets out as the provider instructs.'),
}

# Shown on the page for every service.
EMERGENCY = ('Smell of gas? Do not touch any switch or light a flame. Open doors, leave, and call the LPG emergency '
             'helpline 1906. For fire or immediate danger, call 112.')
