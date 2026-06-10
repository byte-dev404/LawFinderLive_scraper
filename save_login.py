from playwright.sync_api import sync_playwright

email = "Enter your email"
password = "Enter your password"

def login_and_save_state():
    with sync_playwright() as p:
        browser = p.firefox.launch(
            firefox_user_prefs={
                "dom.webdriver.enabled": False,
                "useAutomationExtension": False
            },
            # user_data_dir="browser_profile",
            headless=False
        )
        context = browser.new_context(
            viewport={"width": 720, "height": 480}
        )
        
        page = context.new_page()
        page.goto("https://www.lawfinderlive.com/Account/Login.aspx/")

        try:
            email_input = page.locator("#MainContent_txtEmail")
            password_input = page.locator("#MainContent_txtPass")
    
            email_input.fill(email)
            password_input.fill(password)

        except Exception as e:
            print(f"Auto fill failed, Error: {e}")
            input("Please enter email & pass manually, then press Enter.")
            
        input("Please solve cpatcha, then press Enter...")
        context.storage_state(path="login_state.json")

        print("State saved!")
        context.close()


login_and_save_state()
