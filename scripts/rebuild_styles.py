from backend.modules.styles.seed import SYSTEM_STYLES
from scripts.validate_styles import main
if __name__=='__main__':main();print(f'{len(SYSTEM_STYLES)} profiles are ready for database seeding')

