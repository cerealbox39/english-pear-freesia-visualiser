import os
# Shared inputs (camera params, centerline, plant masks, thumb polygons, colour table).
# Defaults to the checked-in rev20 check-render data; override with PF_DATA.
DATA=os.environ.get('PF_DATA', os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rev20_check'))
