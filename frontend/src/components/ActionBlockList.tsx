import React, { useEffect, useState, useContext } from 'react'; // ✅ `useEffect`, `useState` are used
import { PlusIcon } from 'lucide-react'; // ✅ PlusIcon used in the "Add Another Action Block" button
import ActionBlock from '../components/ActionBlock'; // ✅ used in renderActionBlock()
import { ActionBlockInfo } from '../types'; // ✅ used in typing, including `genUpdateActionKey`, `renderActionBlock`, etc.
import {LanguageContext} from '../LanguageStuff'

const ActionBlockList = ({listActionBlockInfo, setListActionBlockInfo, actionTypePlainText}) => {


  const lang = useContext(LanguageContext)

  const [sheetOptions, setSheetOptions] = useState<string[]>([]); //Sheet options - the options available to select sheets from

  const createActionBlockInfo = () => ({
              
    actionBlockId: Date.now(),
    actionBlockRowIds: [],
    actionSelectedSheet: sheetOptions[0]

  })

  // the default is just one block(with first option selected)
  useEffect( () => {

    if(sheetOptions.length > 0) {

      setListActionBlockInfo( 
        [createActionBlockInfo()]
      )

    }

  }, [sheetOptions] ) //set to default once we fetched the sheetOptions

  // Simulate fetching sheet options from an API
  useEffect(() => {
    const fetchSheetOptions = async () => {
      try {
        const response = await fetch("http://127.0.0.1:8000/get_all_views");
        const viewList = await response.json();
        const viewNames = viewList.map(x => x["name"]);
        console.log(viewNames)

        setSheetOptions(viewNames); // Or just set directly if no delay

      } catch (error) {
        alert("Failed to fetch views:");
        console.log("Failed to fetch views:", error)
      }
    };

    fetchSheetOptions();
  }, []);


  const addActionBlock = () => {

    setListActionBlockInfo((listActionBlockInfo) => {
      const newListActionBlockInfo = [...listActionBlockInfo];

      if( sheetOptions.length > 0 ) { //Cant create action block if dont have sheet options!
        newListActionBlockInfo.push(createActionBlockInfo()); //If we do push a fresh action block
      }

      return newListActionBlockInfo;
    });

    console.log("current : \n", listActionBlockInfo)

  };
  const removeActionBlock = (indexToRemove: number) => {

    setListActionBlockInfo(listActionBlockInfo.filter((_, index) => index !== indexToRemove));

  };

    //Returns a function that updates key key of action with index index
  // (by updating using setState for entire list)
  const genUpdateActionKey = (key: keyof ActionBlockInfo, index: number) => {
    return (value: ActionBlockInfo[typeof key]) => {
      setListActionBlockInfo((prev) => {
        const updated = structuredClone(prev);
        updated[index][key] = value;
        return updated;
      });
    };
  };


  const renderActionBlock = (
  blockInfo: ActionBlockInfo,
  index: number
) => {

    console.log("blockInfo and index and actionBlockRowIds : ", blockInfo , index, blockInfo.actionBlockRowIds )

    return (
      <ActionBlock
        key={blockInfo.actionBlockId}
        index={index}
        onDelete={() => removeActionBlock(index)}
        sheetOptions={sheetOptions}
        info={blockInfo}
        update={{
          selectedSheet: genUpdateActionKey("actionSelectedSheet", index),
          rowIds: genUpdateActionKey("actionBlockRowIds", index),
        }}
        actionTypePlainText={actionTypePlainText}
      />
    );

  };

  return <>
  {listActionBlockInfo.map(renderActionBlock)}
  <button onClick={addActionBlock} className="w-full border-2 border-dashed border-slate-600 rounded-md py-4 flex items-center justify-center text-gray-400 hover:text-indigo-400 hover:border-indigo-500 transition-colors">
          <PlusIcon className="h-5 w-5 mr-2" />
          {lang == "en" ? "Add Another Action Block" : "הוספת פעולה נוספת"}
  </button>
  </>
}

export default ActionBlockList;