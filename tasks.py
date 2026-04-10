from robocorp.tasks import task
from RPA.Browser.Selenium import Selenium
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive
browser = Selenium()
http = HTTP()
pdf = PDF()
archive = Archive()
tables = Tables()


@task
def order_robots_from_RobotSpareBin():
    """Orders robots from RobotSpareBin Industries Inc.
    Saves receipts as PDF, screenshots robots, and zips results."""

    open_order_website()
    orders = get_orders()
    fill_and_submit_orders(orders)
    archive_receipts()


def open_order_website():
    browser.open_available_browser(
        "https://robotsparebinindustries.com/#/robot-order"
    )


def get_orders():
    http.download(
        "https://robotsparebinindustries.com/orders.csv",
        overwrite=True
    )
    return tables.read_table_from_csv("orders.csv")


def fill_and_submit_orders(orders):
    for row in orders:
        close_modal()
        fill_form(row)
        submit_order()
        receipt_html = store_receipt(row["Order number"])
        screenshot_robot(row["Order number"])
        create_pdf(receipt_html, row["Order number"])
        order_another()


def close_modal():
    browser.click_button("OK")


def fill_form(row):
    browser.select_from_list_by_value("head", row["Head"])
    browser.click_element(f'id-body-{row["Body"]}')
    browser.input_text("xpath://input[@placeholder='Enter the part number for the legs']", row["Legs"])
    browser.input_text("address", row["Address"])


def submit_order():
    browser.click_button("Order")
    browser.wait_until_element_is_visible("receipt", timeout=10)


def store_receipt(order_number):
    return browser.get_element_attribute("receipt", "outerHTML")


def screenshot_robot(order_number):
    browser.screenshot(f"output/robot_{order_number}.png")


def create_pdf(receipt_html, order_number):
    pdf.html_to_pdf(receipt_html, f"output/receipt_{order_number}.pdf")
    pdf.add_watermark_image_to_pdf(
        image_path=f"output/robot_{order_number}.png",
        source_path=f"output/receipt_{order_number}.pdf",
        output_path=f"output/receipt_{order_number}.pdf"
    )


def order_another():
    browser.click_button("Order another robot")


def archive_receipts():
    archive.archive_folder_with_zip(
        "output",
        "output/receipts.zip"
    )