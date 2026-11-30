using System;
using System.Collections.Generic;
using System.IO;

namespace SAGE.Compiler;

public static class Macro
{
	public static List<string> Art;

	public static List<string> Audio;

	public static List<string> Data;

	public static string Root;

	public static string Terrain;

	static Macro()
	{
		Art = new List<string>();
		Audio = new List<string>();
		Data = new List<string>();
		Root = null;
		Terrain = null;
		Art.Add("..\\Art");
		Art.Add(".\\Art");
		Audio.Add("..\\Audio");
		Audio.Add(".\\Audio");
		Data.Add(".");
		Data.Add(".\\Mods");
		Data.Add(".\\CnC3Xml");
		Data.Add(".\\SageXml");
	}

	public static Uri Parse(string source)
	{
		Uri baseUri = new Uri(Root);
		if (source.StartsWith("ART:", StringComparison.InvariantCultureIgnoreCase))
		{
			foreach (string item in Art)
			{
				string relativeUri = item + Path.DirectorySeparatorChar + source.Substring(4);
				Uri result;
				if (File.Exists((result = new Uri(baseUri, relativeUri)).LocalPath))
				{
					return result;
				}
			}
			source = Art[0] + Path.DirectorySeparatorChar + source.Substring(4);
			return new Uri(baseUri, source);
		}
		if (source.StartsWith("AUDIO:", StringComparison.InvariantCultureIgnoreCase))
		{
			foreach (string item2 in Audio)
			{
				string relativeUri = item2 + Path.DirectorySeparatorChar + source.Substring(6);
				Uri result;
				if (File.Exists((result = new Uri(baseUri, relativeUri)).LocalPath))
				{
					return result;
				}
			}
			source = Audio[0] + Path.DirectorySeparatorChar + source.Substring(6);
			return new Uri(baseUri, source);
		}
		if (source.StartsWith("DATA:", StringComparison.InvariantCultureIgnoreCase))
		{
			foreach (string datum in Data)
			{
				string relativeUri = datum + Path.DirectorySeparatorChar + source.Substring(5);
				Uri result;
				if (File.Exists((result = new Uri(baseUri, relativeUri)).LocalPath))
				{
					return result;
				}
			}
			source = Data[0] + Path.DirectorySeparatorChar + source.Substring(5);
			return new Uri(baseUri, source);
		}
		return new Uri(source, UriKind.RelativeOrAbsolute);
	}
}
