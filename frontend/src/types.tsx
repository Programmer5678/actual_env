export class ActionType {
  constructor(
    public id: number,
    public plaintext_en: string,
    public plaintext_he: string,
    public uri: string,
    public method: string
  ) {}
}

export const actionTypes: ActionType[] = [
  new ActionType(0, "add", "הוספה", "add_ids", "POST"),
  new ActionType(1, "update", "שינוי", "change_ids", "PUT"),
  new ActionType(2, "remove", "מחיקה", "remove_ids", "PUT"),
  new ActionType(3, "add(allow duplicates)", "הוספה(אפשר ערכים כפולים)", "add_ids_allow_dups_in_input", "PUT"),
  new ActionType(4, "update(allow duplicates)", "שינוי(אפשר ערכים כפולים)", "change_ids_allow_dups_in_input", "PUT"),
];


export interface ActionBlockInfo {
  actionBlockId: number; // Use number since Date.now() returns a number (timestamp)
  actionBlockRowIds: number[];
  actionType: ActionType;
  actionSelectedSheet : string;
}


