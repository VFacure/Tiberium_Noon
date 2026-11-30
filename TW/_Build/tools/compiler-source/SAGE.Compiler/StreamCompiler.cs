using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Xml;
using Files;
using SAGE.Stream;
using SAGE.Xml;

namespace SAGE.Compiler;

public static class StreamCompiler
{
	private static SAGE.Stream.File stream;

	private static GameDefinition game;

	private static Uri baseUri;

	private static Func<string, int, bool, bool> setTitle;

	private static Func<string, bool> setFile;

	private static Func<string, bool> setAsset;

	private static Func<double, bool, bool> setBar;

	private static Random rnd;

	static StreamCompiler()
	{
		rnd = new Random();
	}

	public static uint GetRandom()
	{
		return (uint)rnd.Next(int.MinValue, int.MaxValue);
	}

	private static bool FindSuperclassReference(GameAssetType gameAssetType, List<Asset> assetList, uint[] reference)
	{
		bool flag = false;
		while (gameAssetType.Superclass != null)
		{
			gameAssetType = gameAssetType.Superclass as GameAssetType;
			uint num = StringHasher.Hash(gameAssetType.id);
			foreach (Asset asset in assetList)
			{
				foreach (uint[] assetReference in asset.AssetReferences)
				{
					if (assetReference[0] == num && assetReference[1] == reference[1])
					{
						reference[0] = num;
						flag = true;
						break;
					}
				}
				if (flag)
				{
					break;
				}
			}
			if (flag)
			{
				break;
			}
		}
		return flag;
	}

	private static bool FindSubclassReference(GameAssetType gameAssestType, List<Asset> assetList, ref uint referenceType)
	{
		bool flag = false;
		foreach (GameAssetType subclass in gameAssestType.Subclasses)
		{
			uint num = StringHasher.Hash(subclass.id);
			foreach (Asset asset in assetList)
			{
				if (asset.TypeId == num)
				{
					referenceType = num;
					flag = true;
					break;
				}
			}
			if (flag)
			{
				break;
			}
		}
		if (!flag)
		{
			foreach (GameAssetType subclass2 in gameAssestType.Subclasses)
			{
				if (FindSubclassReference(subclass2, assetList, ref referenceType))
				{
					break;
				}
			}
		}
		return flag;
	}

	private static bool FindSubclassReference(GameAssetType gameAssestType, List<AssetEntry> assetList, ref uint referenceType)
	{
		bool flag = false;
		foreach (GameAssetType subclass in gameAssestType.Subclasses)
		{
			uint num = StringHasher.Hash(subclass.id);
			foreach (AssetEntry asset in assetList)
			{
				if (asset.TypeId == num)
				{
					referenceType = num;
					flag = true;
					break;
				}
			}
			if (flag)
			{
				break;
			}
		}
		if (!flag)
		{
			foreach (GameAssetType subclass2 in gameAssestType.Subclasses)
			{
				if (FindSubclassReference(subclass2, assetList, ref referenceType))
				{
					break;
				}
			}
		}
		return flag;
	}

	public static bool MoveReferencesInfront(ref int idx, List<Asset> assetList, out string errorDescription)
	{
		Asset asset = assetList[idx];
		for (int i = 0; i < asset.AssetReferences.Count; i++)
		{
			for (int j = idx; j < assetList.Count; j++)
			{
				if (assetList[j].TypeId == asset.AssetReferences[i][0] && assetList[j].InstanceId == asset.AssetReferences[i][1])
				{
					Asset asset2 = assetList[j];
					if (asset2.Binary == null)
					{
						errorDescription = $"Cannot resort {asset2.Name} referenced from {asset.Name} as it would lead to a game crash. Please refernce a renamed copy.";
						return false;
					}
					assetList.RemoveAt(j);
					assetList.Insert(idx, asset2);
					if (!MoveReferencesInfront(ref idx, assetList, out errorDescription))
					{
						return false;
					}
					idx++;
					break;
				}
			}
		}
		errorDescription = string.Empty;
		return true;
	}

	private static bool CompileStringHashes(Uri source, Uri outUri, Func<string, int, bool, bool> setTitle, Func<string, bool> setFile, Func<string, bool> setAsset, Func<double, bool, bool> setBar, Func<string, bool> setError)
	{
		bool result = true;
		stream = new SAGE.Stream.File(game.ManifestVersion);
		stream.Header.IsLinked = true;
		stream.Header.Checksum = GetRandom();
		stream.Header.AllTypesHash = game.AllTypesHash;
		string localPath = source.LocalPath;
		string fileNameWithoutExtension = Path.GetFileNameWithoutExtension(localPath);
		localPath = localPath.Substring(0, localPath.LastIndexOf('.'));
		string localPath2 = outUri.LocalPath;
		if (Path.HasExtension(localPath2.TrimEnd(Path.DirectorySeparatorChar)) && !localPath2.EndsWith(Path.DirectorySeparatorChar.ToString()))
		{
			string path = Path.GetDirectoryName(localPath2);
			if (!Directory.Exists(path))
			{
				Directory.CreateDirectory(path);
			}
			localPath2 = localPath2.Substring(0, localPath2.LastIndexOf('.'));
		}
		else
		{
			if (!Directory.Exists(localPath2))
			{
				Directory.CreateDirectory(localPath2);
			}
			localPath2 += fileNameWithoutExtension;
		}
		List<string> processedFiles = new List<string>();
		int fileCount = 1;
		int processedFileCount = 0;
		AssetCompiler.Assets.Clear();
		if (!CompileXml(processedFiles, ref fileCount, ref processedFileCount, source, fileNameWithoutExtension + ".xml", out var ErrorDescription))
		{
			setTitle("ERROR", 0, arg3: false);
			setError(ErrorDescription);
			setBar(0.0, arg2: true);
			return false;
		}
		List<byte[]> list = new List<byte[]>();
		List<byte[]> list2 = new List<byte[]>();
		List<byte[]> list3 = new List<byte[]>();
		if (game.ManifestVersion == 7)
		{
			list.Add(new byte[4] { 0, 0, 187, 186 });
			list2.Add(new byte[4] { 0, 0, 190, 186 });
			list3.Add(new byte[4] { 0, 0, 177, 186 });
		}
		byte[] array = new byte[4];
		FileHelper.SetUInt(stream.Header.Checksum, 0, array);
		list.Add(array);
		list2.Add(array);
		list3.Add(array);
		setBar(0.0, arg2: false);
		setFile(fileNameWithoutExtension + ".manifest");
		setAsset(string.Empty);
		uint num = 0u;
		uint num2 = 0u;
		uint num3 = 0u;
		uint num4 = 0u;
		List<Asset> list4 = new List<Asset>();
		list4.AddRange(AssetCompiler.Assets.Values);
		for (int i = 0; i < list4.Count; i++)
		{
			double num5 = (double)i / (double)list4.Count * 100.0;
			setTitle("Compiling Manifest", (int)num5, arg3: true);
			setBar(num5, arg2: true);
			Asset asset = list4[i];
			AssetEntry assetEntry = null;
			switch (game.ManifestVersion)
			{
			case 5:
				stream.AssetEntries.Add(assetEntry = new AssetEntry5());
				break;
			case 6:
				stream.AssetEntries.Add(assetEntry = new AssetEntry6());
				break;
			case 7:
				stream.AssetEntries.Add(assetEntry = new AssetEntry7());
				break;
			}
			assetEntry.TypeId = asset.TypeId;
			assetEntry.InstanceId = asset.InstanceId;
			assetEntry.TypeHash = asset.TypeHash;
			assetEntry.InstanceHash = asset.InstanceHash;
			assetEntry.AssetReferenceOffset = num;
			assetEntry.AssetReferenceCount = (uint)asset.AssetReferences.Count;
			for (int j = 0; j < asset.AssetReferences.Count; j++)
			{
				byte[] array2 = new byte[8];
				FileHelper.SetUInt(asset.AssetReferences[j][0], 0, array2);
				FileHelper.SetUInt(asset.AssetReferences[j][1], 4, array2);
				stream.AssetReferences.Add(new AssetReference(array2));
			}
			num += (uint)(asset.AssetReferences.Count << 3);
			assetEntry.NameOffset = num2;
			string text = asset.Type + ":" + asset.Name;
			stream.AssetNames.Add(assetEntry.NameOffset, text);
			num2 += (uint)(text.Length + 1);
			if (stream.SourceFiles.ContainsValue(asset.SourceFile))
			{
				foreach (KeyValuePair<uint, string> sourceFile in stream.SourceFiles)
				{
					if (sourceFile.Value == asset.SourceFile)
					{
						assetEntry.SourceFileNameOffset = sourceFile.Key;
						break;
					}
				}
			}
			else
			{
				assetEntry.SourceFileNameOffset = num3;
				stream.SourceFiles.Add(assetEntry.SourceFileNameOffset, asset.SourceFile);
				num3 += (uint)(asset.SourceFile.Length + 1);
			}
			if (asset.Binary == null)
			{
				continue;
			}
			List<byte[]> list5 = new List<byte[]>();
			List<int> list6 = new List<int>();
			List<uint[]> importAssets = new List<uint[]>();
			List<int> list7 = new List<int>();
			int position = 0;
			int length = asset.Binary.Content.Length;
			asset.Binary.GetBinary(game.ManifestVersion, list5, list6, importAssets, list7, ref position, ref length);
			assetEntry.BinaryDataSize = (uint)length;
			if (assetEntry.BinaryDataSize > stream.Header.MaxBinaryChunkSize)
			{
				stream.Header.MaxBinaryChunkSize = assetEntry.BinaryDataSize;
			}
			list.AddRange(list5);
			num4 += (uint)length;
			if (list7.Count != 0)
			{
				assetEntry.RelocationsDataSize = (uint)(list7.Count + 1 << 2);
				byte[] array3 = new byte[assetEntry.RelocationsDataSize];
				for (int k = 0; k < list7.Count; k++)
				{
					FileHelper.SetInt(list7[k], k << 2, array3);
				}
				FileHelper.SetInt(-1, list7.Count << 2, array3);
				if (assetEntry.RelocationsDataSize > stream.Header.MaxRelocationsChunkSize)
				{
					stream.Header.MaxRelocationsChunkSize = assetEntry.RelocationsDataSize;
				}
				list2.Add(array3);
			}
			if (list6.Count != 0)
			{
				assetEntry.ImportsDataSize = (uint)(list6.Count + 1 << 2);
				byte[] array4 = new byte[assetEntry.ImportsDataSize];
				for (int l = 0; l < list6.Count; l++)
				{
					FileHelper.SetInt(list6[l], l << 2, array4);
				}
				FileHelper.SetInt(-1, list6.Count << 2, array4);
				if (assetEntry.ImportsDataSize > stream.Header.MaxImportsChunkSize)
				{
					stream.Header.MaxImportsChunkSize = assetEntry.ImportsDataSize;
				}
				list3.Add(array4);
			}
			if (asset.Binary.CData == null)
			{
				continue;
			}
			List<byte[]> list8 = new List<byte[]>();
			List<int> list9 = new List<int>();
			List<uint[]> list10 = new List<uint[]>();
			List<int> list11 = new List<int>();
			int position2 = 0;
			int length2 = asset.Binary.CData.Content.Length;
			asset.Binary.CData.GetBinary(game.ManifestVersion, list8, list9, list10, list11, ref position2, ref length2);
			byte[] array5 = null;
			if (asset.Binary.IsWritingCDataHead)
			{
				array5 = new byte[32];
				FileHelper.SetUInt(asset.TypeId, 0, array5);
				FileHelper.SetUInt(asset.TypeHash, 4, array5);
				FileHelper.SetUInt(asset.InstanceId, 8, array5);
				FileHelper.SetUInt(asset.InstanceHash, 12, array5);
				FileHelper.SetInt(length2, 16, array5);
				if (list11.Count != 0)
				{
					FileHelper.SetInt((list11.Count << 2) + 4, 20, array5);
				}
				if (list9.Count != 0)
				{
					FileHelper.SetInt((list9.Count << 2) + 4, 24, array5);
				}
				if (list10.Count != 0)
				{
					FileHelper.SetInt(list10.Count << 3, 28, array5);
				}
			}
			if (!Directory.Exists($"{localPath2}{string.Empty}{Path.DirectorySeparatorChar}cdata"))
			{
				Directory.CreateDirectory($"{localPath2}{string.Empty}{Path.DirectorySeparatorChar}cdata");
			}
			using FileStream output = new FileStream(string.Format("{0}{1}{2}cdata{2}{3:x08}.{4:x08}.{5:x08}.{6:x08}.cdata", localPath2, string.Empty, Path.DirectorySeparatorChar, asset.TypeId, asset.TypeHash, asset.InstanceId, asset.InstanceHash), FileMode.Create, FileAccess.Write, FileShare.None);
			using BinaryWriter binaryWriter = new BinaryWriter(output);
			if (asset.Binary.IsWritingCDataHead)
			{
				binaryWriter.Write(array5);
			}
			foreach (byte[] item in list8)
			{
				binaryWriter.Write(item);
			}
			if (list11.Count != 0)
			{
				foreach (int item2 in list11)
				{
					binaryWriter.Write(item2);
				}
				binaryWriter.Write(-1);
			}
			if (list9.Count != 0)
			{
				foreach (int item3 in list9)
				{
					binaryWriter.Write(item3);
				}
				binaryWriter.Write(-1);
			}
			if (list10.Count != 0)
			{
				foreach (uint[] item4 in list10)
				{
					binaryWriter.Write(item4[0]);
					binaryWriter.Write(item4[1]);
				}
			}
			binaryWriter.Flush();
		}
		stream.Header.AssetCount = (uint)list4.Count;
		stream.Header.BinaryDataSize = num4;
		stream.Header.AssetReferenceBufferSize = num;
		stream.Header.AssetNameBufferSize = num2;
		stream.Header.SourceFileNameBufferSize = num3;
		setTitle("Writing...", 0, arg3: false);
		using (FileStream output2 = new FileStream($"{localPath2}{string.Empty}.manifest", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter2 = new BinaryWriter(output2);
			stream.Write(binaryWriter2);
			binaryWriter2.Flush();
		}
		setFile(fileNameWithoutExtension + ".bin");
		using (FileStream output3 = new FileStream($"{localPath2}{string.Empty}.bin", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter3 = new BinaryWriter(output3);
			foreach (byte[] item5 in list)
			{
				binaryWriter3.Write(item5);
			}
			binaryWriter3.Flush();
		}
		setFile(fileNameWithoutExtension + ".relo");
		using (FileStream output4 = new FileStream($"{localPath2}{string.Empty}.relo", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter4 = new BinaryWriter(output4);
			foreach (byte[] item6 in list2)
			{
				binaryWriter4.Write(item6);
			}
			binaryWriter4.Flush();
		}
		setFile(fileNameWithoutExtension + ".imp");
		using (FileStream output5 = new FileStream($"{localPath2}{string.Empty}.imp", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter5 = new BinaryWriter(output5);
			foreach (byte[] item7 in list3)
			{
				binaryWriter5.Write(item7);
			}
			binaryWriter5.Flush();
		}
		return result;
	}

	public static bool CompileStream(GameDefinition game, Uri source, Uri baseUri, Uri outUri, string version, string basePatchStream, bool isMapCompile, string lLod, string mLod, Func<string, int, bool, bool> setTitle, Func<string, bool> setFile, Func<string, bool> setAsset, Func<double, bool, bool> setBar, Func<string, bool> setError)
	{
		bool flag = true;
		stream = new SAGE.Stream.File(game.ManifestVersion);
		stream.Header.IsLinked = true;
		stream.Header.Checksum = GetRandom();
		stream.Header.AllTypesHash = game.AllTypesHash;
		StreamCompiler.game = game;
		StreamCompiler.baseUri = baseUri;
		StreamCompiler.setTitle = setTitle;
		StreamCompiler.setFile = setFile;
		StreamCompiler.setAsset = setAsset;
		StreamCompiler.setBar = setBar;
		List<Asset> list = new List<Asset>();
		string localPath = source.LocalPath;
		string fileNameWithoutExtension = Path.GetFileNameWithoutExtension(localPath);
		localPath = localPath.Substring(0, localPath.LastIndexOf('.'));
		string localPath2 = outUri.LocalPath;
		if (Path.HasExtension(localPath2.TrimEnd(Path.DirectorySeparatorChar)) && !localPath2.EndsWith(Path.DirectorySeparatorChar.ToString()))
		{
			string path = Path.GetDirectoryName(localPath2);
			if (!Directory.Exists(path))
			{
				Directory.CreateDirectory(path);
			}
			localPath2 = localPath2.Substring(0, localPath2.LastIndexOf('.'));
		}
		else
		{
			if (!Directory.Exists(localPath2))
			{
				Directory.CreateDirectory(localPath2);
			}
			localPath2 += fileNameWithoutExtension;
		}
		List<string> processedFiles = new List<string>();
		int fileCount = 1;
		int processedFileCount = 0;
		if (!CompileXml(processedFiles, ref fileCount, ref processedFileCount, source, fileNameWithoutExtension + ".xml", out var ErrorDescription))
		{
			setTitle("ERROR", 0, arg3: false);
			setError(ErrorDescription);
			setBar(0.0, arg2: true);
			return false;
		}
		List<byte[]> list2 = new List<byte[]>();
		List<byte[]> list3 = new List<byte[]>();
		List<byte[]> list4 = new List<byte[]>();
		if (game.ManifestVersion == 7)
		{
			list2.Add(new byte[4] { 0, 0, 187, 186 });
			list3.Add(new byte[4] { 0, 0, 190, 186 });
			list4.Add(new byte[4] { 0, 0, 177, 186 });
		}
		byte[] array = new byte[4];
		FileHelper.SetUInt(stream.Header.Checksum, 0, array);
		list2.Add(array);
		list3.Add(array);
		list4.Add(array);
		setBar(0.0, arg2: false);
		setFile(fileNameWithoutExtension + ".manifest");
		setAsset(string.Empty);
		if (isMapCompile)
		{
			setTitle("Patching...", 0, arg3: false);
			string text = $"worldbuilder{game.WorldBuilderVersion}.manifest";
			stream.StreamReferences.Insert(0, new StreamReference(StreamReferenceType.PATCH, text));
			stream.Header.ReferencedManifestNameBufferSize += (uint)(text.Length + 2);
			SAGE.Stream.File file = null;
			string path2 = $"{game.DefinitionPath}{Path.DirectorySeparatorChar}worldbuilder{game.WorldBuilderVersion}.manifest";
			if (System.IO.File.Exists(path2))
			{
				using FileStream fileStream = new FileStream(path2, FileMode.Open, FileAccess.Read, FileShare.Read);
				using BinaryReader binaryReader = new BinaryReader(fileStream);
				file = new SAGE.Stream.File(binaryReader.ReadBytes((int)fileStream.Length));
			}
			stream.Header.BinaryDataSize = file.Header.BinaryDataSize;
			stream.Header.MaxBinaryChunkSize = file.Header.MaxBinaryChunkSize;
			stream.Header.MaxImportsChunkSize = file.Header.MaxImportsChunkSize;
			stream.Header.MaxRelocationsChunkSize = file.Header.MaxRelocationsChunkSize;
			for (int num = file.AssetEntries.Count - 1; num >= 0; num--)
			{
				string text2 = file.AssetNames[file.AssetEntries[num].NameOffset];
				if (AssetCompiler.Assets.ContainsKey(text2))
				{
					Asset item = AssetCompiler.Assets[text2];
					AssetCompiler.Assets.Remove(text2);
					list.Insert(0, item);
				}
				else
				{
					AssetEntry assetEntry = file.AssetEntries[num];
					bool flag2 = false;
					foreach (Asset item3 in list)
					{
						foreach (uint[] assetReference3 in item3.AssetReferences)
						{
							if (assetEntry.TypeId == assetReference3[0] && assetEntry.InstanceId == assetReference3[1])
							{
								flag2 = true;
								break;
							}
						}
						if (flag2)
						{
							break;
						}
					}
					if (!flag2)
					{
						foreach (Asset value in AssetCompiler.Assets.Values)
						{
							foreach (uint[] assetReference4 in value.AssetReferences)
							{
								if (assetEntry.TypeId == assetReference4[0] && assetEntry.InstanceId == assetReference4[1])
								{
									flag2 = true;
									break;
								}
							}
							if (!flag2)
							{
								foreach (uint[] weakAssetReference in value.WeakAssetReferences)
								{
									if (assetEntry.TypeId == weakAssetReference[0] && assetEntry.InstanceId == weakAssetReference[1])
									{
										flag2 = true;
										break;
									}
								}
							}
							if (flag2)
							{
								continue;
							}
							uint[] array2 = new uint[2] { assetEntry.TypeId, assetEntry.InstanceId };
							foreach (GameAssetType gameAssetType in game.Assets.GameAssetTypes)
							{
								if (StringHasher.Hash(gameAssetType.id) == array2[0])
								{
									flag2 = FindSuperclassReference(gameAssetType, list, array2);
									break;
								}
							}
							if (flag2)
							{
								continue;
							}
							List<Asset> list5 = new List<Asset>();
							list5.AddRange(AssetCompiler.Assets.Values);
							foreach (GameAssetType gameAssetType2 in game.Assets.GameAssetTypes)
							{
								if (StringHasher.Hash(gameAssetType2.id) == array2[0])
								{
									flag2 = FindSuperclassReference(gameAssetType2, list5, array2);
									break;
								}
							}
						}
					}
					if (flag2)
					{
						string[] array3 = text2.Split(':');
						Asset asset = new Asset(array3[0], file.AssetEntries[num].TypeHash, array3[1], file.AssetEntries[num].InstanceHash, file.SourceFiles[file.AssetEntries[num].SourceFileNameOffset]);
						for (uint num2 = 0u; num2 < file.AssetEntries[num].AssetReferenceCount; num2++)
						{
							AssetReference assetReference = file.AssetReferences[(int)((file.AssetEntries[num].AssetReferenceOffset >> 3) + num2)];
							asset.AssetReferences.Add(new uint[2] { assetReference.TypeId, assetReference.InstanceId });
						}
						list.Insert(0, asset);
					}
				}
			}
		}
		else if (basePatchStream != null)
		{
			setTitle("Reading Base Manifest...", 0, arg3: false);
			string[] array4 = basePatchStream.Split(',');
			stream.StreamReferences.Insert(0, new StreamReference(StreamReferenceType.PATCH, array4[0]));
			stream.Header.ReferencedManifestNameBufferSize += (uint)(array4[0].Length + 2);
			SAGE.Stream.File file2 = null;
			if (System.IO.File.Exists(array4[1]))
			{
				using FileStream fileStream2 = new FileStream(array4[1], FileMode.Open, FileAccess.Read, FileShare.Read);
				using BinaryReader binaryReader2 = new BinaryReader(fileStream2);
				file2 = new SAGE.Stream.File(binaryReader2.ReadBytes((int)fileStream2.Length));
			}
			stream.Header.BinaryDataSize = file2.Header.BinaryDataSize;
			stream.Header.MaxBinaryChunkSize = file2.Header.MaxBinaryChunkSize;
			stream.Header.MaxImportsChunkSize = file2.Header.MaxImportsChunkSize;
			stream.Header.MaxRelocationsChunkSize = file2.Header.MaxRelocationsChunkSize;
			for (int i = 0; i < file2.AssetEntries.Count; i++)
			{
				string text3 = file2.AssetNames[file2.AssetEntries[i].NameOffset];
				if (AssetCompiler.Assets.ContainsKey(text3))
				{
					Asset item2 = AssetCompiler.Assets[text3];
					AssetCompiler.Assets.Remove(text3);
					list.Add(item2);
					continue;
				}
				string[] array5 = text3.Split(':');
				Asset asset2 = new Asset(array5[0], file2.AssetEntries[i].TypeHash, array5[1], file2.AssetEntries[i].InstanceHash, file2.SourceFiles[file2.AssetEntries[i].SourceFileNameOffset]);
				for (uint num3 = 0u; num3 < file2.AssetEntries[i].AssetReferenceCount; num3++)
				{
					AssetReference assetReference2 = file2.AssetReferences[(int)((file2.AssetEntries[i].AssetReferenceOffset >> 3) + num3)];
					asset2.AssetReferences.Add(new uint[2] { assetReference2.TypeId, assetReference2.InstanceId });
				}
				list.Add(asset2);
			}
		}
		list.AddRange(AssetCompiler.Assets.Values);
		if (SAGE.RecoveryCompatibility.Enabled) RecoveryTypeResolution.LoadExternal(game);
		for (int j = 0; j < list.Count; j++)
		{
			double num4 = (double)j / (double)list.Count * 100.0;
			setTitle("Resolving references", (int)num4, arg3: true);
			if (!list[j].IsNew)
			{
				continue;
			}
			bool flag3 = false;
			if (list[j].AssetReferences.Count == 0)
			{
				continue;
			}
			foreach (uint[] assetReference5 in list[j].AssetReferences)
			{
				flag3 = false;
				List<Asset> list6 = new List<Asset>();
				foreach (Asset item4 in list)
				{
					if (item4.InstanceId == assetReference5[1])
					{
						list6.Add(item4);
						if (item4.TypeId == assetReference5[0])
						{
							flag3 = true;
							break;
						}
					}
				}
				if (!flag3 && SAGE.RecoveryCompatibility.Enabled)
					flag3 = RecoveryTypeResolution.Resolve(game, list6, assetReference5);
				// The recovery resolver already checks the complete stock global
				// catalog by instance ID. Preserve unresolved IDs without the old
				// fallback, which repeatedly loads manifests and matches types only.
				if (SAGE.RecoveryCompatibility.Enabled) continue;
				if (flag3)
				{
					continue;
				}
				List<SAGE.Stream.File> list7 = new List<SAGE.Stream.File>();
				foreach (StreamReference streamReference in stream.StreamReferences)
				{
					if (streamReference.ReferenceType != StreamReferenceType.REFERENCE)
					{
						continue;
					}
					if (streamReference.Path.StartsWith("static"))
					{
						string path3 = $"{game.DefinitionPath}{Path.DirectorySeparatorChar}static{game.WorldBuilderVersion}.manifest";
						if (!System.IO.File.Exists(path3))
						{
							continue;
						}
						using FileStream fileStream3 = new FileStream(path3, FileMode.Open, FileAccess.Read, FileShare.Read);
						using BinaryReader binaryReader3 = new BinaryReader(fileStream3);
						list7.Add(new SAGE.Stream.File(binaryReader3.ReadBytes((int)fileStream3.Length)));
					}
					else
					{
						if (!streamReference.Path.StartsWith("global"))
						{
							continue;
						}
						string path4 = $"{game.DefinitionPath}{Path.DirectorySeparatorChar}global{game.WorldBuilderVersion}.manifest";
						if (!System.IO.File.Exists(path4))
						{
							continue;
						}
						using FileStream fileStream4 = new FileStream(path4, FileMode.Open, FileAccess.Read, FileShare.Read);
						using BinaryReader binaryReader4 = new BinaryReader(fileStream4);
						list7.Add(new SAGE.Stream.File(binaryReader4.ReadBytes((int)fileStream4.Length)));
					}
				}
				foreach (GameAssetType gameAssetType3 in game.Assets.GameAssetTypes)
				{
					if (StringHasher.Hash(gameAssetType3.id) != assetReference5[0])
					{
						continue;
					}
					if (FindSubclassReference(gameAssetType3, list6, ref assetReference5[0]))
					{
						break;
					}
					foreach (SAGE.Stream.File item5 in list7)
					{
						if (flag3 = FindSubclassReference(gameAssetType3, item5.AssetEntries, ref assetReference5[0]))
						{
							break;
						}
					}
					if (flag3)
					{
					}
					break;
				}
			}
		}
		for (int k = 0; k < list.Count; k++)
		{
			if (list[k].Binary != null)
			{
				double num5 = (double)k / (double)list.Count * 100.0;
				setTitle("Sorting", (int)num5, arg3: true);
				setBar(num5, arg2: true);
				if (!MoveReferencesInfront(ref k, list, out ErrorDescription))
				{
					setTitle("ERROR", 0, arg3: false);
					setError(ErrorDescription);
					setBar(0.0, arg2: true);
					return false;
				}
			}
		}
		uint num6 = 0u;
		uint num7 = 0u;
		uint num8 = 0u;
		uint num9 = 0u;
		for (int l = 0; l < list.Count; l++)
		{
			double num10 = (double)l / (double)list.Count * 100.0;
			setTitle("Compiling Manifest", (int)num10, arg3: true);
			setBar(num10, arg2: true);
			Asset asset3 = list[l];
			AssetEntry assetEntry2 = null;
			switch (game.ManifestVersion)
			{
			case 5:
				stream.AssetEntries.Add(assetEntry2 = new AssetEntry5());
				break;
			case 6:
				stream.AssetEntries.Add(assetEntry2 = new AssetEntry6());
				break;
			case 7:
				stream.AssetEntries.Add(assetEntry2 = new AssetEntry7());
				break;
			}
			assetEntry2.TypeId = asset3.TypeId;
			assetEntry2.InstanceId = asset3.InstanceId;
			assetEntry2.TypeHash = asset3.TypeHash;
			assetEntry2.InstanceHash = asset3.InstanceHash;
			assetEntry2.AssetReferenceOffset = num6;
			assetEntry2.AssetReferenceCount = (uint)asset3.AssetReferences.Count;
			for (int m = 0; m < asset3.AssetReferences.Count; m++)
			{
				byte[] array6 = new byte[8];
				FileHelper.SetUInt(asset3.AssetReferences[m][0], 0, array6);
				FileHelper.SetUInt(asset3.AssetReferences[m][1], 4, array6);
				stream.AssetReferences.Add(new AssetReference(array6));
			}
			num6 += (uint)(asset3.AssetReferences.Count << 3);
			assetEntry2.NameOffset = num7;
			string text4 = asset3.Type + ":" + asset3.Name;
			stream.AssetNames.Add(assetEntry2.NameOffset, text4);
			num7 += (uint)(text4.Length + 1);
			if (stream.SourceFiles.ContainsValue(asset3.SourceFile))
			{
				foreach (KeyValuePair<uint, string> sourceFile in stream.SourceFiles)
				{
					if (sourceFile.Value == asset3.SourceFile)
					{
						assetEntry2.SourceFileNameOffset = sourceFile.Key;
						break;
					}
				}
			}
			else
			{
				assetEntry2.SourceFileNameOffset = num8;
				stream.SourceFiles.Add(assetEntry2.SourceFileNameOffset, asset3.SourceFile);
				num8 += (uint)(asset3.SourceFile.Length + 1);
			}
			if (asset3.Binary == null)
			{
				continue;
			}
			List<byte[]> list8 = new List<byte[]>();
			List<int> list9 = new List<int>();
			List<uint[]> importAssets = new List<uint[]>();
			List<int> list10 = new List<int>();
			int position = 0;
			int length = asset3.Binary.Content.Length;
			asset3.Binary.GetBinary(game.ManifestVersion, list8, list9, importAssets, list10, ref position, ref length);
			assetEntry2.BinaryDataSize = (uint)length;
			if (assetEntry2.BinaryDataSize > stream.Header.MaxBinaryChunkSize)
			{
				stream.Header.MaxBinaryChunkSize = assetEntry2.BinaryDataSize;
			}
			list2.AddRange(list8);
			num9 += (uint)length;
			if (list10.Count != 0)
			{
				assetEntry2.RelocationsDataSize = (uint)(list10.Count + 1 << 2);
				byte[] array7 = new byte[assetEntry2.RelocationsDataSize];
				for (int n = 0; n < list10.Count; n++)
				{
					FileHelper.SetInt(list10[n], n << 2, array7);
				}
				FileHelper.SetInt(-1, list10.Count << 2, array7);
				if (assetEntry2.RelocationsDataSize > stream.Header.MaxRelocationsChunkSize)
				{
					stream.Header.MaxRelocationsChunkSize = assetEntry2.RelocationsDataSize;
				}
				list3.Add(array7);
			}
			if (list9.Count != 0)
			{
				assetEntry2.ImportsDataSize = (uint)(list9.Count + 1 << 2);
				byte[] array8 = new byte[assetEntry2.ImportsDataSize];
				for (int num11 = 0; num11 < list9.Count; num11++)
				{
					FileHelper.SetInt(list9[num11], num11 << 2, array8);
				}
				FileHelper.SetInt(-1, list9.Count << 2, array8);
				if (assetEntry2.ImportsDataSize > stream.Header.MaxImportsChunkSize)
				{
					stream.Header.MaxImportsChunkSize = assetEntry2.ImportsDataSize;
				}
				list4.Add(array8);
			}
			if (asset3.Binary.CData == null)
			{
				continue;
			}
			List<byte[]> list11 = new List<byte[]>();
			List<int> list12 = new List<int>();
			List<uint[]> list13 = new List<uint[]>();
			List<int> list14 = new List<int>();
			int position2 = 0;
			int length2 = asset3.Binary.CData.Content.Length;
			asset3.Binary.CData.GetBinary(game.ManifestVersion, list11, list12, list13, list14, ref position2, ref length2);
			byte[] array9 = null;
			if (asset3.Binary.IsWritingCDataHead)
			{
				array9 = new byte[32];
				FileHelper.SetUInt(asset3.TypeId, 0, array9);
				FileHelper.SetUInt(asset3.TypeHash, 4, array9);
				FileHelper.SetUInt(asset3.InstanceId, 8, array9);
				FileHelper.SetUInt(asset3.InstanceHash, 12, array9);
				FileHelper.SetInt(length2, 16, array9);
				if (list14.Count != 0)
				{
					FileHelper.SetInt((list14.Count << 2) + 4, 20, array9);
				}
				if (list12.Count != 0)
				{
					FileHelper.SetInt((list12.Count << 2) + 4, 24, array9);
				}
				if (list13.Count != 0)
				{
					FileHelper.SetInt(list13.Count << 3, 28, array9);
				}
			}
			if (!Directory.Exists($"{localPath2}{version}{Path.DirectorySeparatorChar}cdata"))
			{
				Directory.CreateDirectory($"{localPath2}{version}{Path.DirectorySeparatorChar}cdata");
			}
			using FileStream output = new FileStream(string.Format("{0}{1}{2}cdata{2}{3:x08}.{4:x08}.{5:x08}.{6:x08}.cdata", localPath2, version, Path.DirectorySeparatorChar, asset3.TypeId, asset3.TypeHash, asset3.InstanceId, asset3.InstanceHash), FileMode.Create, FileAccess.Write, FileShare.None);
			using BinaryWriter binaryWriter = new BinaryWriter(output);
			if (asset3.Binary.IsWritingCDataHead)
			{
				binaryWriter.Write(array9);
			}
			foreach (byte[] item6 in list11)
			{
				binaryWriter.Write(item6);
			}
			if (list14.Count != 0)
			{
				foreach (int item7 in list14)
				{
					binaryWriter.Write(item7);
				}
				binaryWriter.Write(-1);
			}
			if (list12.Count != 0)
			{
				foreach (int item8 in list12)
				{
					binaryWriter.Write(item8);
				}
				binaryWriter.Write(-1);
			}
			if (list13.Count != 0)
			{
				foreach (uint[] item9 in list13)
				{
					binaryWriter.Write(item9[0]);
					binaryWriter.Write(item9[1]);
				}
			}
			binaryWriter.Flush();
		}
		stream.Header.AssetCount = (uint)list.Count;
		stream.Header.BinaryDataSize = num9;
		stream.Header.AssetReferenceBufferSize = num6;
		stream.Header.AssetNameBufferSize = num7;
		stream.Header.SourceFileNameBufferSize = num8;
		setTitle("Writing...", 0, arg3: false);
		using (FileStream output2 = new FileStream($"{localPath2}{version}.manifest", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter2 = new BinaryWriter(output2);
			stream.Write(binaryWriter2);
			binaryWriter2.Flush();
		}
		setFile(fileNameWithoutExtension + ".bin");
		using (FileStream output3 = new FileStream($"{localPath2}{version}.bin", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter3 = new BinaryWriter(output3);
			foreach (byte[] item10 in list2)
			{
				binaryWriter3.Write(item10);
			}
			binaryWriter3.Flush();
		}
		setFile(fileNameWithoutExtension + ".relo");
		using (FileStream output4 = new FileStream($"{localPath2}{version}.relo", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter4 = new BinaryWriter(output4);
			foreach (byte[] item11 in list3)
			{
				binaryWriter4.Write(item11);
			}
			binaryWriter4.Flush();
		}
		setFile(fileNameWithoutExtension + ".imp");
		using (FileStream output5 = new FileStream($"{localPath2}{version}.imp", FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using BinaryWriter binaryWriter5 = new BinaryWriter(output5);
			foreach (byte[] item12 in list4)
			{
				binaryWriter5.Write(item12);
			}
			binaryWriter5.Flush();
		}
		if (lLod != null || mLod != null)
		{
			foreach (AssetEntry assetEntry3 in stream.AssetEntries)
			{
				assetEntry3.BinaryDataSize = 0u;
				assetEntry3.RelocationsDataSize = 0u;
				assetEntry3.ImportsDataSize = 0u;
			}
			if (mLod != null)
			{
				setTitle("Writing Medium LOD...", 0, arg3: false);
				stream.Header.Checksum = GetRandom();
				FileHelper.SetUInt(stream.Header.Checksum, 0, array);
				if (stream.StreamReferences[0].ReferenceType == StreamReferenceType.PATCH)
				{
					stream.Header.ReferencedManifestNameBufferSize -= (uint)(stream.StreamReferences[0].Path.Length + 1);
					stream.StreamReferences.RemoveAt(0);
				}
				stream.StreamReferences.Insert(0, new StreamReference(StreamReferenceType.PATCH, mLod));
				stream.Header.ReferencedManifestNameBufferSize += (uint)(mLod.Length + 2);
				using (FileStream output6 = new FileStream($"{localPath2}_m{version}.manifest", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter6 = new BinaryWriter(output6);
					stream.Write(binaryWriter6);
					binaryWriter6.Flush();
				}
				setFile(fileNameWithoutExtension + ".bin");
				using (FileStream output7 = new FileStream($"{localPath2}_m{version}.bin", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter7 = new BinaryWriter(output7);
					binaryWriter7.Write(array);
					binaryWriter7.Flush();
				}
				setFile(fileNameWithoutExtension + ".relo");
				using (FileStream output8 = new FileStream($"{localPath2}_m{version}.relo", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter8 = new BinaryWriter(output8);
					binaryWriter8.Write(array);
					binaryWriter8.Flush();
				}
				setFile(fileNameWithoutExtension + ".imp");
				using (FileStream output9 = new FileStream($"{localPath2}_m{version}.imp", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter9 = new BinaryWriter(output9);
					binaryWriter9.Write(array);
					binaryWriter9.Flush();
				}
				if (version != null)
				{
					using FileStream output10 = new FileStream($"{localPath2}_m.version", FileMode.Create, FileAccess.Write, FileShare.None);
					using BinaryWriter binaryWriter10 = new BinaryWriter(output10);
					byte[] array10 = new byte[version.Length + 1];
					FileHelper.SetString(version + "\n", 0, array10);
					binaryWriter10.Write(array10);
					binaryWriter10.Flush();
				}
			}
			if (lLod != null)
			{
				setTitle("Writing Low LOD...", 0, arg3: false);
				stream.Header.Checksum = GetRandom();
				FileHelper.SetUInt(stream.Header.Checksum, 0, array);
				if (stream.StreamReferences[0].ReferenceType == StreamReferenceType.PATCH)
				{
					stream.Header.ReferencedManifestNameBufferSize -= (uint)(stream.StreamReferences[0].Path.Length + 1);
					stream.StreamReferences.RemoveAt(0);
				}
				stream.StreamReferences.Insert(0, new StreamReference(StreamReferenceType.PATCH, lLod));
				stream.Header.ReferencedManifestNameBufferSize += (uint)(lLod.Length + 2);
				using (FileStream output11 = new FileStream($"{localPath2}_l{version}.manifest", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter11 = new BinaryWriter(output11);
					stream.Write(binaryWriter11);
					binaryWriter11.Flush();
				}
				setFile(fileNameWithoutExtension + ".bin");
				using (FileStream output12 = new FileStream($"{localPath2}_l{version}.bin", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter12 = new BinaryWriter(output12);
					binaryWriter12.Write(array);
					binaryWriter12.Flush();
				}
				setFile(fileNameWithoutExtension + ".relo");
				using (FileStream output13 = new FileStream($"{localPath2}_l{version}.relo", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter13 = new BinaryWriter(output13);
					binaryWriter13.Write(array);
					binaryWriter13.Flush();
				}
				setFile(fileNameWithoutExtension + ".imp");
				using (FileStream output14 = new FileStream($"{localPath2}_l{version}.imp", FileMode.Create, FileAccess.Write, FileShare.None))
				{
					using BinaryWriter binaryWriter14 = new BinaryWriter(output14);
					binaryWriter14.Write(array);
					binaryWriter14.Flush();
				}
				if (version != null)
				{
					using FileStream output15 = new FileStream($"{localPath2}_l.version", FileMode.Create, FileAccess.Write, FileShare.None);
					using BinaryWriter binaryWriter15 = new BinaryWriter(output15);
					byte[] array11 = new byte[version.Length + 1];
					FileHelper.SetString(version + "\n", 0, array11);
					binaryWriter15.Write(array11);
					binaryWriter15.Flush();
				}
			}
		}
		if (version != null)
		{
			using FileStream output16 = new FileStream($"{localPath2}.version", FileMode.Create, FileAccess.Write, FileShare.None);
			using BinaryWriter binaryWriter16 = new BinaryWriter(output16);
			byte[] array12 = new byte[version.Length + 1];
			FileHelper.SetString(version + "\n", 0, array12);
			binaryWriter16.Write(array12);
			binaryWriter16.Flush();
		}
		setTitle("Done.", 0, arg3: false);
		setFile(string.Empty);
		setBar(100.0, arg2: true);
		setTitle("Gathering Hash Table", 0, arg3: false);
		setBar(0.0, arg2: false);
		Dictionary<uint, string> dictionary = new Dictionary<uint, string>();
		string path5 = Path.Combine(game.DefinitionPath, "stringhashes.bin");
		if (System.IO.File.Exists(path5))
		{
			using FileStream fileStream5 = new FileStream(path5, FileMode.Open, FileAccess.Read, FileShare.Read);
			byte[] array13 = new byte[fileStream5.Length];
			fileStream5.Read(array13, 0, array13.Length);
			int num12 = FileHelper.GetInt(8, array13);
			int num13 = 16;
			for (int num14 = 0; num14 < num12; num14++)
			{
				uint uInt = FileHelper.GetUInt(num13, array13);
				num13 += 4;
				int length3 = FileHelper.GetInt(num13, array13);
				num13 += 4;
				dictionary.Add(uInt, FileHelper.GetString(FileHelper.GetInt(num13, array13) + 4, array13, length3));
				num13 += 4;
			}
		}
		foreach (Asset item13 in list)
		{
			if (!dictionary.ContainsKey(item13.InstanceId))
			{
				dictionary.Add(item13.InstanceId, item13.Name);
			}
		}
		path5 = Path.Combine(Environment.CurrentDirectory, "stringhashes.xml");
		using (FileStream output17 = new FileStream(path5, FileMode.Create, FileAccess.Write, FileShare.None))
		{
			using XmlWriter xmlWriter = XmlWriter.Create(output17, new XmlWriterSettings
			{
				Encoding = Encoding.UTF8,
				Indent = true,
				IndentChars = "    "
			});
			xmlWriter.WriteStartDocument();
			xmlWriter.WriteStartElement("AssetDeclaration", "uri:ea.com:eala:asset");
			xmlWriter.WriteStartElement("StringHashTable");
			xmlWriter.WriteAttributeString("id", "TheStringTable");
			foreach (KeyValuePair<uint, string> item14 in dictionary)
			{
				xmlWriter.WriteStartElement("StringAndHash");
				xmlWriter.WriteAttributeString("Hash", item14.Key.ToString());
				xmlWriter.WriteAttributeString("Text", item14.Value);
				xmlWriter.WriteEndElement();
			}
			xmlWriter.WriteEndElement();
			xmlWriter.WriteEndElement();
			xmlWriter.WriteEndDocument();
		}
		flag |= CompileStringHashes(new Uri(path5), outUri, setTitle, setFile, setAsset, setBar, setError);
		StreamCompiler.game = null;
		StreamCompiler.baseUri = null;
		StreamCompiler.setTitle = null;
		StreamCompiler.setFile = null;
		StreamCompiler.setAsset = null;
		StreamCompiler.setBar = null;
		return flag;
	}

	private static bool CompileXml(List<string> processedFiles, ref int fileCount, ref int processedFileCount, Uri currentFile, string sourceMacro, out string ErrorDescription, bool isTempXml = false)
	{
		if (!processedFiles.Contains(currentFile.ToString()))
		{
			List<Uri> list = new List<Uri>();
			AssetDeclaration assetDeclaration;
			if ((assetDeclaration = AssetDeclaration.Load(currentFile.LocalPath, sourceMacro)) != null)
			{
				if (assetDeclaration.Includes != null && assetDeclaration.Includes.Include != null)
				{
					Include[] include = assetDeclaration.Includes.Include;
					foreach (Include include2 in include)
					{
						if (include2.Type == IncludeType.REFERENCE)
						{
							string text = include2.Source.Substring(0, include2.Source.Length - 3) + "manifest";
							if (text.Contains(":"))
							{
								text = text.Substring(text.IndexOf(':') + 1);
							}
							stream.StreamReferences.Add(new StreamReference(StreamReferenceType.REFERENCE, text));
							stream.Header.ReferencedManifestNameBufferSize += (uint)(text.Length + 2);
							continue;
						}
						Uri uri = Macro.Parse(include2.Source);
						if (!uri.IsAbsoluteUri)
						{
							uri = new Uri(currentFile, uri);
						}
						if (!System.IO.File.Exists(uri.LocalPath))
						{
							continue;
						}
						if (include2.Type == IncludeType.ALL)
						{
							fileCount++;
							if (!CompileXml(processedFiles, ref fileCount, ref processedFileCount, uri, include2.Source, out ErrorDescription))
							{
								return false;
							}
						}
						else if (include2.Type == IncludeType.INSTANCE)
						{
							list.Add(uri);
						}
					}
				}
				if (!isTempXml)
				{
					setFile(baseUri.MakeRelativeUri(currentFile).ToString());
				}
				if (assetDeclaration.Defines != null && assetDeclaration.Defines.Define != null)
				{
					Define[] define = assetDeclaration.Defines.Define;
					foreach (Define define2 in define)
					{
						if (define2.Override)
						{
							if (Defines.Define.ContainsKey(define2.Name))
							{
								Defines.Define[define2.Name] = define2.Value;
								break;
							}
						}
						else if (Defines.Define.ContainsKey(define2.Name))
						{
							break;
						}
						Defines.Define.Add(define2.Name, define2.Value);
					}
				}
				if (list.Count != 0)
				{
				}
				if (!AssetCompiler.Compile(currentFile, assetDeclaration, game, out ErrorDescription, setAsset, isTempXml))
				{
					return false;
				}
				if (!isTempXml)
				{
					AssetCompiler.TempAssets.Clear();
					processedFiles.Add(currentFile.ToString());
				}
			}
		}
		if (!isTempXml)
		{
			double num = (double)(++processedFileCount) / (double)fileCount * 100.0;
			setTitle("Compiling Assets", (int)num, arg3: true);
			setBar(num, arg2: true);
		}
		ErrorDescription = string.Empty;
		return true;
	}
}
