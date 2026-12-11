/**
 * Google Apps Script (Code.gs) — Backend สำหรับ PEA Fleet & Mileage Log (Lab 4)
 * วิธีติดตั้ง:
 * 1. สร้าง Google Sheet ใหม่ ตั้งชื่อแท็บแรกว่า "FleetLog"
 * 2. ใส่หัวตารางแถวที่ 1: Timestamp | Plate | Driver | Destination | OdoStart | OdoEnd | DistanceKm | EnergyType | EnergyCost | Status
 * 3. ไปที่ Extensions > Apps Script วางโค้ดนี้แล้วกด Deploy > New deployment > Web app (Who has access: Anyone)
 * 4. นำ Web App URL ที่ได้ไปวางในหน้า pea-fleet-log.html
 */

const SHEET_NAME = "FleetLog";

function doGet() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
  const rows = sheet.getDataRange().getValues();
  if (rows.length <= 1) {
    return ContentService.createTextOutput(JSON.stringify({ ok: true, data: [] }))
      .setMimeType(ContentService.MimeType.JSON);
  }
  const headers = rows[0];
  const data = rows.slice(1).reverse().slice(0, 30).map(r => {
    const obj = {};
    headers.forEach((h, i) => obj[h] = r[i]);
    return obj;
  });
  return ContentService.createTextOutput(JSON.stringify({ ok: true, data }))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
  const body = JSON.parse(e.postData.contents);
  const odoStart = Number(body.odoStart || 0);
  const odoEnd = Number(body.odoEnd || 0);
  const distance = Math.max(0, odoEnd - odoStart);

  sheet.appendRow([
    new Date(),
    body.plate || "",
    body.driver || "",
    body.destination || "",
    odoStart,
    odoEnd,
    distance,
    body.energyType || "EV",
    Number(body.energyCost || 0),
    body.status || "คืนรถแล้ว"
  ]);

  return ContentService.createTextOutput(JSON.stringify({ ok: true, distance }))
    .setMimeType(ContentService.MimeType.JSON);
}
