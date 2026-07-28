from openpyxl import load_workbook


def add_data(excel_file, row, column, data):
    workbook = load_workbook(excel_file)
    sheet = workbook.active

    sheet.cell(row=row, column=column).value = data

    workbook.save(excel_file)
    workbook.close()

    return {
        "message": "Data added successfully.",
        "row": row,
        "column": column,
        "data": data,
    }


def add_data_range(excel_file, cell_range, data):
    workbook = load_workbook(excel_file)
    sheet = workbook.active

    cells = sheet[cell_range]

    flat_cells = []
    for row in cells:
        for cell in row:
            flat_cells.append(cell)

    for cell, value in zip(flat_cells, data):
        cell.value = value

    workbook.save(excel_file)
    workbook.close()

    return {
        "message": "Data range added successfully.",
        "cell_range": cell_range,
        "values_added": len(data),
    }


def delete_cell_data(excel_file, cell):
    workbook = load_workbook(excel_file)
    sheet = workbook.active

    sheet[cell].value = None

    workbook.save(excel_file)
    workbook.close()

    return {
        "message": "Cell data deleted successfully.",
        "cell": cell,
    }


def delete_cell_range(excel_file, cell_range):
    workbook = load_workbook(excel_file)
    sheet = workbook.active

    cells = sheet[cell_range]

    for row in cells:
        for cell in row:
            cell.value = None

    workbook.save(excel_file)
    workbook.close()

    return {
        "message": "Cell range deleted successfully.",
        "cell_range": cell_range,
    }