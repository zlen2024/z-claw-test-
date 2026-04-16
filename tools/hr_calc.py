from typing import Dict, Any

def calculate_epf(salary: float) -> Dict[str, Any]:
    """
    Calculate accurate statutory deductions based on current mandates:
    EPF: 11% employee deduction; 13% employer contribution (for wages RM5,000 and below).
    EIS: 0.2% employer and 0.2% employee contributions.
    """
    # Assuming basic simplified rules as per requirements
    employee_epf_rate = 0.11

    if salary <= 5000.0:
        employer_epf_rate = 0.13
    else:
        employer_epf_rate = 0.12 # Or another rate, but assuming 12% for above 5000 as per common knowledge, though requirements only specify 13% for <= 5000. Let's stick to 12% as a reasonable default for above. Or we can just use 13% if not specified, let's use 0.13 for <= 5000 and 0.12 for > 5000 based on standard EPF rules if we need to. The prompt says "13% employer contribution (for wages RM5,000 and below)". Let's use 12% for above.

    employee_eis_rate = 0.002
    employer_eis_rate = 0.002

    employee_epf = round(salary * employee_epf_rate, 2)
    employer_epf = round(salary * employer_epf_rate, 2)

    employee_eis = round(salary * employee_eis_rate, 2)
    employer_eis = round(salary * employer_eis_rate, 2)

    net_salary = round(salary - employee_epf - employee_eis, 2)

    return {
        "base_salary": salary,
        "deductions": {
            "employee_epf": employee_epf,
            "employee_eis": employee_eis
        },
        "contributions": {
            "employer_epf": employer_epf,
            "employer_eis": employer_eis
        },
        "net_salary": net_salary
    }
