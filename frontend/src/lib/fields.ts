export const FIELD_LABELS: Record<string, string> = {
  supplier: "Fournisseur",
  invoice_number: "Numéro de facture",
  invoice_date: "Date de facture",
  due_date: "Date d'échéance",
  total_before_tax: "Total HT",
  tax_amount: "Montant de taxe",
  total_including_tax: "Total TTC",
  currency: "Devise",
  contract_title: "Titre du contrat",
  parties: "Parties",
  contract_reference: "Référence",
  start_date: "Date de début",
  end_date: "Date de fin",
  important_information: "Informations importantes",
  form_type: "Type de formulaire",
  field_names: "Noms des champs",
  field_values: "Valeurs des champs",
  document_category: "Catégorie du document",
  reference: "Référence",
  date: "Date",
  issuing_organization: "Organisme émetteur",
};

export const CATEGORY_FIELDS: Record<string, string[]> = {
  invoice: [
    "supplier",
    "invoice_number",
    "invoice_date",
    "due_date",
    "total_before_tax",
    "tax_amount",
    "total_including_tax",
    "currency",
  ],
  contract: [
    "contract_title",
    "parties",
    "contract_reference",
    "start_date",
    "end_date",
    "important_information",
  ],
  form: ["form_type", "field_names", "field_values", "important_information"],
  administrative: [
    "document_category",
    "reference",
    "date",
    "issuing_organization",
    "important_information",
  ],
};

export function missingFields(category: string, data: Record<string, unknown> | undefined): string[] {
  const keys = CATEGORY_FIELDS[category] ?? Object.keys(data ?? {});
  return keys.filter((key) => {
    const value = data?.[key];
    return value == null || value === "" || (Array.isArray(value) && value.length === 0);
  });
}
