export const actionTypes = {
  "add": { uri: "add_ids", method: "POST" },
  "update": { uri: "change_ids", method: "PUT" },
  "remove": { uri: "remove_ids", method: "PUT" },
  "add(allow duplicates)": { uri: "add_ids_allow_dups_in_input", method: "PUT" },
  "update(allow duplicates)": { uri: "change_ids_allow_dups_in_input", method: "PUT" }
} as const;

export type ActionType = keyof typeof actionTypes; 

export interface ActionBlockInfo {
  actionBlockId: number; // Use number since Date.now() returns a number (timestamp)
  actionBlockRowIds: number[];
  actionType: ActionType;
  actionSelectedSheet : string;
}


