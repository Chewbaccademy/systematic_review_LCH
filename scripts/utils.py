import pandas as pd
import re


def peekaboo(d:pd.DataFrame, colname:str) -> list:
    itemset = set()

    for item in d[colname].values:
        if isinstance(item, list):
            itemset = itemset.union(set(item))
        elif pd.isnull(item):
            itemset = itemset.union(set([None]))

    itemlist = list(itemset)
    return sorted(itemlist, key=lambda x: (x is not None, x))



def clean_list_column(d:pd.DataFrame, colname:str, cleaner_dict:dict={}) -> pd.Series:

    new_column = d[colname].copy(deep=False)

    for index, item in new_column.items():
        if isinstance(item, list):
            new_item = item[:]
            for ind, value in enumerate(new_item):
                if value in cleaner_dict:
                    new_item[ind] = cleaner_dict[value]
            new_column[index] = new_item # pyright: ignore[reportCallIssue, reportArgumentType]

    return new_column


def clean_column(d:pd.DataFrame, colname:str, cleaner_dict:dict={}) -> pd.Series:

    new_column = d[colname].copy(deep=False)
    uppercase_dict = dict()
    for key, value in cleaner_dict.items():
        if isinstance(key, str):
            uppercase_dict[key.upper()] = value
        else:
            uppercase_dict[key] = value

    for index, item in new_column.items():
        if isinstance(item, str):
            uppercase_item = item.upper()
        else:
            uppercase_item = item
        if uppercase_item in uppercase_dict:
            new_column[index] = uppercase_dict[uppercase_item] # pyright: ignore[reportCallIssue, reportArgumentType]

    return new_column


def detect_columns(dataf:pd.DataFrame, col_name:str):
    column_reg =  r"^" + re.escape(col_name) + r'(_\d+)*$'
    return [c for c in dataf.columns if re.match(column_reg, c)]


def clean_multiple_columns(d:pd.DataFrame, colname:list[str], cleaner_dict:dict={}) -> pd.DataFrame:

    new_df = d.copy()

    for c in colname:
        new_df[c] = clean_column(d, c, cleaner_dict)

    return new_df


def clean_multiple_columns_based_on_other_columns(d:pd.DataFrame, colname_source:list[str], colname_target:list[str], cleaner_dict:dict={}) -> pd.DataFrame:

    new_df = d.copy()

    for c in colname:
        new_df[c] = clean_column(d, c, cleaner_dict)

    return new_df





def clean_multiple_columns_from_regex(d:pd.DataFrame, colname:str, cleaner_dict:dict={}):
    columns_list = detect_columns(d, colname)
    return clean_multiple_columns(d, columns_list, cleaner_dict)

def peekaboo_from_regex(d:pd.DataFrame, colname:str) -> list:
    columns_list = detect_columns(d, colname)
    itemset = set()

    for c in columns_list:
        itemset = itemset.union(set(d[c].unique()))

    itemlist = list(itemset)
    return sorted(itemlist, key=lambda x: (not pd.isnull(x), x))

def generate_dict_from_peekaboo(d:pd.DataFrame, colname:str) -> str:
    itemlist = peekaboo_from_regex(d, colname)
    return "{" + ",\n".join([f"\"{item}\": \"\"" for item in itemlist]) + "}"

def generate_diff_dict_from_peekaboo(d:pd.DataFrame, colname:str, basis_dict:dict) -> str:
    itemlist = peekaboo_from_regex(d, colname)
    already_in = [key.upper() for key in basis_dict.keys()]
    new_items = []
    for item in itemlist:
        if isinstance(item, str):
            uppercase_item = item.upper()
        else:
            uppercase_item = item
        if uppercase_item not in already_in:
            new_items.append(item)
    return "{" + ",\n".join([f"\"{item}\": \"\"" for item in new_items]) + "}"



def drop_values_from_column(column:pd.Series, values_to_drop:list=[]) -> pd.Series:

    new_column = column.copy(deep=False)

    for index, item in new_column.items():
        if isinstance(item, list):
            new_item = []
            for ind, value in enumerate(item):
                if value not in values_to_drop:
                    new_item.append(value)
            if len(new_item) == 0:
                new_column.drop(index, axis="index", inplace=True)
            else:
                new_column[index] = new_item # pyright: ignore[reportCallIssue, reportArgumentType]

    return new_column