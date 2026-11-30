using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using Microsoft.Win32;
using SAGE.WrathEdXML.AssetDefinition;
using SAGE.WrathEdXML.GameDefinition;

namespace SAGE;

public class GameDefinition
{
	public string id { get; private set; }

	public short ManifestVersion { get; private set; }

	public uint AllTypesHash { get; private set; }

	public string WorldBuilderVersion { get; private set; }

	public ColorType ThemeColor { get; private set; }

	public string DocPath { get; private set; }

	public List<StreamDefinition> Streams { get; private set; }

	public AssetDefinition Assets { get; private set; }

	public string DefinitionPath { get; private set; }

	public GameDefinition(Game game, Func<string, bool> status)
	{
		if (game != null)
		{
			id = game.id;
			ManifestVersion = game.ManifestVersion;
			AllTypesHash = game.AllTypesHash;
			WorldBuilderVersion = game.WorldBuilderVersion;
			ThemeColor = game.ThemeColor;
			if (Registry.LocalMachine.OpenSubKey(game.RegistryEntry.Key) != null && Registry.LocalMachine.OpenSubKey(game.RegistryEntry.Key).GetValue(game.RegistryEntry.Value) != null)
			{
				DocPath = string.Format("{0}{1}{2}{1}Mods", Environment.GetFolderPath(Environment.SpecialFolder.Personal), Path.DirectorySeparatorChar, Registry.LocalMachine.OpenSubKey(game.RegistryEntry.Key).GetValue(game.RegistryEntry.Value).ToString());
			}
			else
			{
				DocPath = string.Empty;
			}
			Streams = new List<StreamDefinition>();
			foreach (StreamType item in game.Stream)
			{
				Streams.Add(new StreamDefinition(item));
			}
			DefinitionPath = string.Format("{0}{1}Games{1}{2}", Path.GetDirectoryName(Assembly.GetEntryAssembly().Location), Path.DirectorySeparatorChar, id);
			Assets = new AssetDefinition();
			getAssetDefinitions(new DirectoryInfo(DefinitionPath), status);
			foreach (BaseAssetType assetType2 in Assets.AssetTypes)
			{
				if (!(assetType2.GetType() == typeof(AssetType)))
				{
					continue;
				}
				foreach (BaseAssetType assetType3 in Assets.AssetTypes)
				{
					if (assetType3.GetType() == typeof(AssetType))
					{
						AssetType assetType = assetType3 as AssetType;
						if (assetType.Entries != null && assetType.Entries[0].GetType() == typeof(EntryInheritanceType) && (assetType.Entries[0] as EntryInheritanceType).AssetType == assetType2.id)
						{
							assetType2.Subclasses.Add(assetType);
							assetType.Superclass = assetType2;
						}
					}
				}
			}
			{
				foreach (GameAssetType gameAssetType in Assets.GameAssetTypes)
				{
					foreach (GameAssetType gameAssetType2 in Assets.GameAssetTypes)
					{
						if (gameAssetType2.Entries != null && gameAssetType2.Entries[0].GetType() == typeof(EntryInheritanceType) && (gameAssetType2.Entries[0] as EntryInheritanceType).AssetType == gameAssetType.id)
						{
							gameAssetType.Subclasses.Add(gameAssetType2);
							gameAssetType2.Superclass = gameAssetType;
						}
					}
				}
				return;
			}
		}
		id = "None";
	}

	private void getAssetDefinitions(DirectoryInfo source, Func<string, bool> status)
	{
		DirectoryInfo[] directories = source.GetDirectories();
		foreach (DirectoryInfo source2 in directories)
		{
			getAssetDefinitions(source2, status);
		}
		FileInfo[] files = source.GetFiles();
		foreach (FileInfo fileInfo in files)
		{
			if (!(fileInfo.Extension != ".xml"))
			{
				status(fileInfo.Name);
				Assets.Merge(new AssetDefinition(SAGE.WrathEdXML.AssetDefinition.AssetDefinition.Load(fileInfo.FullName)));
			}
		}
	}
}
