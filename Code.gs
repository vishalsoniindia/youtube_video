/**
 * Google Apps Script backend for the location-capture test page.
 *
 * Bind this script to the Google Sheet that should receive rows
 * (Extensions → Apps Script from inside the sheet), then deploy it
 * as a Web App. See README.md for step-by-step deployment.
 */

// The spreadsheet to write to, by ID (the part of the sheet URL between /d/ and /edit).
var SHEET_ID = "1-C-LzKQG_vmWjwANbCe2-kkPliw_5LgCPZIhBK7bY14";
// Which tab to write to. "" = the first/active tab.
var SHEET_NAME = "";

var HEADERS = [
  "Time",
  "Latitude",
  "Longitude",
  "Accuracy (m)",
  "Google Maps Link",
  "User Agent"
];

function getSheet_() {
  var ss = SpreadsheetApp.openById(SHEET_ID);
  return SHEET_NAME ? ss.getSheetByName(SHEET_NAME) : ss.getSheets()[0];
}

function doPost(e) {
  try {
    var data = JSON.parse(e.postData.contents);

    var sheet = getSheet_();

    // Add a header row automatically if the sheet is empty.
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(HEADERS);
    }

    // Prefer the ISO time sent by the client; fall back to server time.
    var time = data.time ? new Date(data.time) : new Date();

    sheet.appendRow([
      time,
      data.lat,
      data.lng,
      data.accuracy,
      data.mapsLink,
      data.userAgent
    ]);

    // Make the Google Maps link clickable in the sheet.
    if (data.mapsLink) {
      var row = sheet.getLastRow();
      var linkCell = sheet.getRange(row, 5); // column 5 = Google Maps Link
      var richText = SpreadsheetApp.newRichTextValue()
        .setText(data.mapsLink)
        .setLinkUrl(data.mapsLink)
        .build();
      linkCell.setRichTextValue(richText);
    }

    return ContentService
      .createTextOutput("ok")
      .setMimeType(ContentService.MimeType.TEXT);

  } catch (err) {
    return ContentService
      .createTextOutput("error: " + err)
      .setMimeType(ContentService.MimeType.TEXT);
  }
}

// Optional: lets you open the /exec URL in a browser to confirm it is live.
function doGet() {
  return ContentService
    .createTextOutput("Location capture endpoint is running.")
    .setMimeType(ContentService.MimeType.TEXT);
}
