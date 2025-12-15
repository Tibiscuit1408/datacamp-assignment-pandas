"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using `geopandas`.
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def reformate(df, column):
    df[column] = df[column].astype(str).apply(
        lambda x: x[1:] if x.startswith('0') else x)
    return df


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.read_csv("./data/referendum.csv", sep=';')
    regions = pd.read_csv("./data/regions.csv", sep=',')
    departments = pd.read_csv("./data/departments.csv", sep=',')

    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    regions = reformate(regions, "code")
    departments = reformate(departments, "region_code")

    merged = pd.merge(regions, departments,
                      how="inner", left_on="code",
                      right_on="region_code",
                      suffixes=["_reg", "_dep"]).dropna()
    cols_to_keep = ["code_reg", "name_reg", "code_dep", "name_dep"]

    return merged[cols_to_keep].reset_index(drop=True)


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    regions_and_departments = reformate(regions_and_departments, "code_dep")
    referendum = reformate(referendum, "Department code")
    referendum = referendum[~referendum["Department code"].str.startswith("Z")]
    merged = pd.merge(regions_and_departments,
                      referendum,
                      how="right", left_on="code_dep",
                      right_on="Department code").dropna()

    return merged.reset_index(drop=True)


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    referendum_and_areas = referendum_and_areas[['code_reg', 'name_reg',
                                                 'Registered',
                                                 'Abstentions', 'Null',
                                                 'Choice A', 'Choice B']]
    referendum_and_areas = referendum_and_areas.groupby(['code_reg',
                                                         'name_reg'],
                                                        as_index=True).sum(
                                                        numeric_only=True)
    return referendum_and_areas.reset_index().set_index("code_reg")


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    regions = gpd.read_file("./data/regions.geojson")
    final_df = pd.merge(referendum_result_by_regions, regions,
                        left_on='code_reg', right_on='code')
    final_df['ratio'] = final_df["Choice A"]/(
        final_df["Choice B"] + final_df["Choice A"]
        )
    final_df = gpd.GeoDataFrame(final_df[['geometry', 'ratio', 'name_reg']])
    final_df.plot(column='ratio', legend=True)
    return final_df


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)
    print(len(referendum_results))

    plot_referendum_map(referendum_results)
    plt.show()
