// ==========================================
// 1. CONFIGURATION
// ==========================================
const CONFIG = {
  API_URL: "https://data-migration-taupe.vercel.app/register",
  ADMIN_EMAIL: Session.getActiveUser().getEmail(),
  STATUS_COL: 7, // Column G
  COLORS: {
    SUCCESS: "#E6F4EA", // Green
    ERROR: "#FCE8E6",   // Red
    PENDING: "#FFF8E1"  // Yellow
  }
};

// ==========================================
// 2. MENU & TRIGGERS
// ==========================================
function onOpen() {
  SpreadsheetApp.getUi().createMenu('🔹 System Admin')
    .addItem('Sync Selected Row', 'manualSync')
    .addItem('Export JSON', 'exportToJson')
    .addToUi();
}

// Installable Trigger: Run on "Change" event
function onRowAdded(e) {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  const lastRow = sheet.getLastRow();
  
  if (lastRow < 2) return;
  
  // Idempotency check: Only process if Status is empty
  const status = sheet.getRange(lastRow, CONFIG.STATUS_COL).getValue();
  if (status !== "") return;

  processRow(sheet, lastRow);
}

// ==========================================
// 3. CONTROLLER (Main Logic)
// ==========================================
function processRow(sheet, rowIndex) {
  const rowRange = sheet.getRange(rowIndex, 1, 1, 6);
  const rowData = rowRange.getValues()[0];
  const [timestamp, name, email, course, dept, phone] = rowData;
  const statusCell = sheet.getRange(rowIndex, CONFIG.STATUS_COL);

  // Validate
  const validationErrors = validateData(email, phone);
  
  if (validationErrors.length > 0) {
    handleError(sheet, rowRange, statusCell, name, rowIndex, validationErrors);
    return;
  }

  //Sync to Backend
  const payload = { name, email, course, dept, phone: String(phone) };
  const result = sendToApi(payload);

  if (result.success) {
    statusCell.setValue("✅ Synced");
    rowRange.setBackground(CONFIG.COLORS.SUCCESS);
  } else {
    statusCell.setValue(`⚠️ API Error: ${result.message}`);
    rowRange.setBackground(CONFIG.COLORS.PENDING);
  }
}

// ==========================================
// 4. VALIDATORS
// ==========================================
function validateData(email, phone) {
  const errors = [];
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  
  if (!email || !emailRegex.test(email)) errors.push("Invalid Email");
  if (!phone) errors.push("Missing Phone");
  
  return errors;
}

// ==========================================
// 5. SERVICES (API & Email)
// ==========================================
function sendToApi(payload) {
  try {
    const options = {
      method: "post",
      contentType: "application/json",
      payload: JSON.stringify(payload),
      muteHttpExceptions: true
    };
    
    const response = UrlFetchApp.fetch(CONFIG.API_URL, options);
    const code = response.getResponseCode();
    
    if (code === 200) {
      return { success: true };
    } else {
      return { success: false, message: `HTTP ${code}` };
    }
  } catch (e) {
    return { success: false, message: "Connection Failed" };
  }
}

function handleError(sheet, rowRange, statusCell, name, rowIndex, errors) {
  const errorMsg = errors.join(", ");
  
  // UI Update
  statusCell.setValue(`❌ ${errorMsg}`);
  rowRange.setBackground(CONFIG.COLORS.ERROR);
  
  // Email Notification
  if (CONFIG.ADMIN_EMAIL) {
    MailApp.sendEmail({
      to: CONFIG.ADMIN_EMAIL,
      subject: `🚨 Data Alert: Row ${rowIndex}`,
      body: `Validation Failed for ${name}.\nErrors: ${errorMsg}\nPlease check the spreadsheet.`
    });
  }
}

// ==========================================
// 6. UTILITIES
// ==========================================
function manualSync() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  const row = sheet.getActiveCell().getRow();
  if (row > 1) processRow(sheet, row);
}

function exportToJson() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  const data = sheet.getDataRange().getValues();
  const headers = data.shift();
  
  const json = data.map(row => {
    let obj = {};
    headers.forEach((h, i) => obj[h] = row[i]);
    return obj;
  });

  const output = HtmlService.createHtmlOutput(`<textarea style='width:100%; height:90%'>${JSON.stringify(json, null, 2)}</textarea>`)
    .setWidth(600).setHeight(400);
  SpreadsheetApp.getUi().showModalDialog(output, 'JSON Export');
}